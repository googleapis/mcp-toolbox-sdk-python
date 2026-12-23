# Copyright 2026 Google LLC
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

import inspect
import logging
from typing import Any, Awaitable, Callable, Dict, Mapping, Optional, Union, cast

import toolbox_core
from fastapi.openapi.models import OAuth2, OAuthFlowAuthorizationCode, OAuthFlows
from google.adk.auth.auth_credential import (
    AuthCredential,
    AuthCredentialTypes,
    OAuth2Auth,
)
from google.adk.auth.auth_tool import AuthConfig
from google.adk.tools.base_tool import BaseTool
from google.adk.tools.tool_context import ToolContext
from google.genai.types import FunctionDeclaration, Schema, Type
from toolbox_core.protocol import (
    AdditionalPropertiesSchema,
    ParameterSchema,
    TelemetryAttributes,
)
from toolbox_core.tool import ToolboxTool as CoreToolboxTool
from typing_extensions import override

from .client import USER_TOKEN_CONTEXT_VAR
from .credentials import CredentialConfig, CredentialType


class ToolboxTool(BaseTool):
    """
    A tool that delegates to a remote Toolbox tool, integrated with ADK.
    """

    def __init__(
        self,
        core_tool: CoreToolboxTool,
        auth_config: Optional[CredentialConfig] = None,
        adk_token_getters: Optional[Mapping[str, Any]] = None,
        telemetry_attributes: Optional[
            Union[
                TelemetryAttributes,
                Callable[[], TelemetryAttributes],
                Callable[[ToolContext], TelemetryAttributes],
                Callable[[], Awaitable[TelemetryAttributes]],
                Callable[[ToolContext], Awaitable[TelemetryAttributes]],
            ]
        ] = None,
    ):
        """
        Args:
            core_tool: The underlying toolbox_core.py tool instance.
            auth_config: Credential configuration to handle interactive flows.
            adk_token_getters: Tool-specific auth token getters.
            telemetry_attributes: Telemetry attributes (model, user id, agent
                id) sent to the server with each invocation. Either a static
                TelemetryAttributes instance, or a callable resolved on every
                invocation; callables taking one argument receive the live
                ToolContext, mirroring the auth token getter pattern.
        """
        # We act as a proxy.
        # We need to extract metadata from the core tool to satisfy BaseTool's contract.

        name = getattr(core_tool, "__name__", None)
        if not name:
            raise ValueError(f"Core tool {core_tool} must have a valid __name__")

        description = getattr(core_tool, "__doc__", None)
        if not description:
            raise ValueError(
                f"Core tool {name} must have a valid __doc__ (description)"
            )

        super().__init__(
            name=name,
            description=description,
            # Pass empty custom_metadata as it is not currently used
            custom_metadata={},
        )
        self._core_tool = core_tool
        self._auth_config = auth_config
        self._adk_token_getters = adk_token_getters or {}
        self._telemetry_attributes = telemetry_attributes

    def _param_type_to_schema_type(self, param_type: str) -> Type:
        type_map = {
            "string": Type.STRING,
            "integer": Type.INTEGER,
            "float": Type.NUMBER,
            "number": Type.NUMBER,
            "boolean": Type.BOOLEAN,
            "array": Type.ARRAY,
            "object": Type.OBJECT,
        }
        return type_map.get(param_type, Type.STRING)

    def _build_schema(self, param: Any) -> Schema:
        """Builds a Schema from a parameter."""
        param_type = getattr(param, "type", "string")
        schema_type = self._param_type_to_schema_type(param_type)

        properties = {}
        required = []
        schema_items = None
        schema_additional_properties: Optional[Union[Schema, bool]] = None

        if schema_type == Type.ARRAY:
            if hasattr(param, "items") and param.items:
                schema_items = self._build_schema(param.items)
        elif schema_type == Type.OBJECT:
            nested_properties = getattr(param, "properties", None)
            if nested_properties:
                for k, v in nested_properties.items():
                    properties[k] = self._build_schema(v)
                    if getattr(v, "required", False):
                        required.append(k)
            add_props = getattr(param, "additionalProperties", None)
            if isinstance(add_props, bool):
                schema_additional_properties = add_props
            elif add_props is not None:
                schema_additional_properties = self._build_schema(add_props)
        return Schema(
            type=schema_type,
            description=getattr(param, "description", "") or "",
            properties=properties or None,
            required=required or None,
            items=schema_items,
            additional_properties=schema_additional_properties,
        )

    @override
    def _get_declaration(self) -> Optional[FunctionDeclaration]:
        """Gets the function declaration for the tool."""
        properties = {}
        required = []

        # We do not use `google.genai.types.FunctionDeclaration.from_callable`
        # here because it explicitly drops argument descriptions from the schema
        # properties, lumping them all into the root description instead.
        if hasattr(self._core_tool, "_params") and self._core_tool._params:
            for param in self._core_tool._params:
                properties[param.name] = self._build_schema(param)
                if param.required:
                    required.append(param.name)

        parameters = (
            Schema(
                type=Type.OBJECT,
                properties=properties,
                required=required or None,
            )
            if properties
            else None
        )

        return FunctionDeclaration(
            name=self.name, description=self.description, parameters=parameters
        )

    @override
    async def run_async(
        self,
        args: Dict[str, Any],
        tool_context: ToolContext,
    ) -> Any:
        # Auth token getters resolved for this invocation are bound onto a
        # per-invocation copy of the core tool. They must never be assigned
        # back to self._core_tool: a ToolboxTool instance can be shared across
        # users and sessions, and persisting one caller's getter would let
        # later invocations skip the auth check and run with that caller's
        # credentials.
        target_tool = self._core_tool
        reset_token = None

        try:
            if self._adk_token_getters:
                # Pre-filter toolset getters to avoid unused-token errors from the core tool.
                # Binding ADK getters first updates remaining auth requirements before 3LO OAuth,
                # and passing one map registers alternative auth sources atomically.
                needed_services = set()
                for reqs in target_tool._required_authn_params.values():
                    needed_services.update(reqs)
                needed_services.update(target_tool._required_authz_tokens)

                adk_getters: Dict[str, Any] = {}
                for service, getter in self._adk_token_getters.items():
                    if (
                        service in needed_services
                        and service not in target_tool._auth_service_token_getters
                    ):
                        sig = inspect.signature(getter)

                        if len(sig.parameters) == 1:
                            bound_getter: Any = lambda t=getter, ctx=tool_context: t(
                                ctx
                            )
                        else:
                            bound_getter = getter

                        adk_getters[service] = bound_getter

                if adk_getters:
                    target_tool = target_tool.add_auth_token_getters(adk_getters)

            # Check if USER_IDENTITY is configured
            if (
                self._auth_config
                and self._auth_config.type == CredentialType.USER_IDENTITY
            ):
                requires_auth = (
                    len(target_tool._required_authn_params) > 0
                    or len(target_tool._required_authz_tokens) > 0
                )

                if requires_auth:
                    if (
                        not self._auth_config.client_id
                        or not self._auth_config.client_secret
                    ):
                        raise ValueError(
                            "USER_IDENTITY requires client_id and client_secret"
                        )

                    # Construct ADK AuthConfig
                    scopes = self._auth_config.scopes or [
                        "openid",
                        "profile",
                        "email",
                    ]
                    scope_dict = {s: "" for s in scopes}

                    auth_config_adk = AuthConfig(
                        auth_scheme=OAuth2(
                            flows=OAuthFlows(
                                authorizationCode=OAuthFlowAuthorizationCode(
                                    authorizationUrl="https://accounts.google.com/o/oauth2/auth",
                                    tokenUrl="https://oauth2.googleapis.com/token",
                                    scopes=scope_dict,
                                )
                            )
                        ),
                        raw_auth_credential=AuthCredential(
                            auth_type=AuthCredentialTypes.OAUTH2,
                            oauth2=OAuth2Auth(
                                client_id=self._auth_config.client_id,
                                client_secret=self._auth_config.client_secret,
                            ),
                        ),
                    )

                    # Check if we already have credentials from a previous exchange
                    try:
                        # Try to load credential from credential service first (persists across sessions)
                        creds = None
                        try:
                            if tool_context._invocation_context.credential_service:
                                creds = await tool_context._invocation_context.credential_service.load_credential(
                                    auth_config=auth_config_adk,
                                    callback_context=tool_context,
                                )
                        except ValueError:
                            # Credential service might not be initialized
                            pass

                        if not creds:
                            # Fallback to session state (get_auth_response returns AuthCredential if found)
                            creds = tool_context.get_auth_response(auth_config_adk)

                        if creds and creds.oauth2 and creds.oauth2.access_token:
                            reset_token = USER_TOKEN_CONTEXT_VAR.set(
                                creds.oauth2.access_token
                            )

                            # Bind the token to the per-invocation core tool so it constructs headers properly
                            needed_services = set()
                            for requested_service in list(
                                target_tool._required_authn_params.values()
                            ) + list(target_tool._required_authz_tokens):
                                if isinstance(requested_service, list):
                                    needed_services.update(requested_service)
                                else:
                                    needed_services.add(requested_service)

                            token_val = (
                                creds.oauth2.id_token or creds.oauth2.access_token
                            )
                            oauth_getters = {
                                s: (lambda t=token_val: t)
                                for s in needed_services
                                if s not in target_tool._auth_service_token_getters
                            }
                            if oauth_getters:
                                target_tool = target_tool.add_auth_token_getters(
                                    oauth_getters
                                )

                            # Once we use it from get_auth_response, save it to the auth service for future use
                            try:
                                if tool_context._invocation_context.credential_service:
                                    auth_config_adk.exchanged_auth_credential = creds
                                    await tool_context._invocation_context.credential_service.save_credential(
                                        auth_config=auth_config_adk,
                                        callback_context=tool_context,
                                    )
                            except Exception as e:
                                logging.debug(
                                    f"Failed to save credential to service: {e}"
                                )
                        else:
                            tool_context.request_credential(auth_config_adk)
                            return {
                                "error": f"OAuth2 Credentials required for {self.name}. A consent link has been generated for the user. Do NOT attempt to run this tool again until the user confirms they have logged in."
                            }
                    except Exception as e:
                        if "credential" in str(e).lower() or isinstance(e, ValueError):
                            raise e

                        logging.warning(
                            f"Unexpected error in get_auth_response during User Identity (OAuth2) retrieval: {e}. "
                            "Falling back to request_credential.",
                            exc_info=True,
                        )
                        tool_context.request_credential(auth_config_adk)
                        return {
                            "error": f"OAuth2 Credentials required for {self.name}. A consent link has been generated for the user. Do NOT attempt to run this tool again until the user confirms they have logged in."
                        }

            # Resolve telemetry attributes onto the same per-invocation copy of
            # the core tool. Like the auth getters above, this must not be
            # assigned back to self._core_tool: attributes resolved from one
            # ToolContext (e.g. a user id) would otherwise persist and leak
            # into later invocations served by this same tool instance.
            core_tool = target_tool
            telemetry_attributes = await self._resolve_telemetry_attributes(
                tool_context
            )
            if telemetry_attributes is not None:
                core_tool = core_tool.add_telemetry_attributes(telemetry_attributes)

            # Execute the core tool
            return await core_tool(**args)
        finally:
            if reset_token:
                USER_TOKEN_CONTEXT_VAR.reset(reset_token)

    async def _resolve_telemetry_attributes(
        self, tool_context: ToolContext
    ) -> Optional[TelemetryAttributes]:
        """Resolves the configured telemetry attributes for one invocation.

        Static instances are returned as-is. Callables are invoked on every
        call; 1-arity callables receive the live tool_context (same arity
        sniffing as adk_token_getters) and may be sync or async.
        """
        attributes = self._telemetry_attributes
        if attributes is None or isinstance(attributes, TelemetryAttributes):
            return attributes

        sig = inspect.signature(attributes)
        if self._accepts_tool_context_arg(sig, tool_context):
            context_getter = cast(
                Union[
                    Callable[[ToolContext], TelemetryAttributes],
                    Callable[[ToolContext], Awaitable[TelemetryAttributes]],
                ],
                attributes,
            )
            resolved = context_getter(tool_context)
        else:
            no_arg_getter = cast(
                Union[
                    Callable[[], TelemetryAttributes],
                    Callable[[], Awaitable[TelemetryAttributes]],
                ],
                attributes,
            )
            resolved = no_arg_getter()
        if inspect.isawaitable(resolved):
            resolved = await resolved
        return self._validate_resolved_telemetry_attributes(resolved)

    def _validate_resolved_telemetry_attributes(
        self, resolved: Any
    ) -> Optional[TelemetryAttributes]:
        if resolved is None or isinstance(resolved, TelemetryAttributes):
            return resolved
        raise TypeError(
            "telemetry_attributes callable must return TelemetryAttributes or None"
        )

    def _accepts_tool_context_arg(
        self, sig: inspect.Signature, tool_context: ToolContext
    ) -> bool:
        """Returns whether a callable signature can receive ToolContext."""
        try:
            sig.bind(tool_context)
            return True
        except TypeError:
            return False

    def bind_params(
        self,
        bound_params: Optional[Dict[str, Any]] = None,
        *,
        bounded_params: Optional[Dict[str, Any]] = None,
    ) -> "ToolboxTool":
        """Bind parameters, accepting the legacy bounded_params keyword."""
        if bounded_params is not None:
            if bound_params is not None:
                raise TypeError("Pass either bound_params or bounded_params, not both")
            bound_params = bounded_params
        if bound_params is None:
            raise TypeError("bind_params() requires a parameter mapping")
        new_core_tool = self._core_tool.bind_params(bound_params)
        # Return a new wrapper
        return ToolboxTool(
            core_tool=new_core_tool,
            auth_config=self._auth_config,
            adk_token_getters=self._adk_token_getters,
            telemetry_attributes=self._telemetry_attributes,
        )

    def bind_param(self, param_name: str, param_value: Any) -> "ToolboxTool":
        """Allows runtime binding of a parameter, delegating to core tool."""
        return self.bind_params({param_name: param_value})

    def bind_secure_params(self, bound_secure_params: Dict[str, Any]) -> "ToolboxTool":
        """Allows runtime binding of secure parameters, delegating to core tool."""
        new_core_tool = self._core_tool.bind_secure_params(bound_secure_params)
        return ToolboxTool(
            core_tool=new_core_tool,
            auth_config=self._auth_config,
            adk_token_getters=self._adk_token_getters,
            telemetry_attributes=self._telemetry_attributes,
        )

    def bind_secure_param(self, param_name: str, param_value: Any) -> "ToolboxTool":
        """Allows runtime binding of a secure parameter, delegating to core tool."""
        return self.bind_secure_params({param_name: param_value})
