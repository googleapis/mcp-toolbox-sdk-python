# Copyright 2025 Google LLC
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

import asyncio
import json
import urllib.parse
from abc import ABC, abstractmethod
from typing import Any, Mapping, Optional, Union

from aiohttp import ClientResponse, ClientSession

from .. import version
from ..exceptions import ToolInvocationError
from ..itransport import ITransport
from ..protocol import (
    AdditionalPropertiesSchema,
    ParameterSchema,
    Protocol,
    TelemetryAttributes,
    ToolSchema,
)
from . import telemetry

# Characters percent-encoded (uppercase hex) in toolset names, so that a name
# always stays a single URL path segment: "%", "/", "\", "?" and "#" change how
# the URL is parsed, and URL parsers delete or trim spaces and ASCII control
# characters (for example ".\t." would become a ".." segment). Every other
# character is left for aiohttp to encode exactly as before, because the
# Toolbox server matches the raw path segment.
_TOOLSET_NAME_ESCAPES = str.maketrans(
    {
        char: f"%{ord(char):02X}"
        for char in ["%", "/", "\\", "?", "#", " ", "\x7f", *map(chr, range(0x20))]
    }
)


class _McpHttpTransportBase(ITransport, ABC):
    """Base transport for MCP protocols."""

    def __init__(
        self,
        base_url: str,
        session: Optional[ClientSession] = None,
        protocol: Protocol = Protocol.MCP,
        client_name: Optional[str] = None,
        client_version: Optional[str] = None,
        telemetry_enabled: bool = False,
        supported_protocols: Optional[list[str]] = None,
        raise_on_error: bool = False,
    ):
        parsed = urllib.parse.urlsplit(base_url)
        path = parsed.path
        if path.endswith("/mcp"):
            path += "/"
        elif "/mcp/" not in path:
            path = path.rstrip("/") + "/mcp/"

        # Reconstruct the URL with the updated path, preserving query parameters
        self._mcp_base_url = urllib.parse.urlunsplit(parsed._replace(path=path))
        self._protocol_version = protocol.value
        self._server_version: Optional[str] = None

        self._client_name = client_name
        self._client_version = client_version
        self._telemetry_enabled = telemetry.resolve_telemetry_enabled(telemetry_enabled)
        self._supported_protocols = (
            supported_protocols or Protocol.get_supported_mcp_versions()
        )
        self._raise_on_error = raise_on_error

        self._tracer: Optional[telemetry.Tracer] = None
        self._operation_duration_histogram: Optional[telemetry.Histogram] = None
        self._session_duration_histogram: Optional[telemetry.Histogram] = None
        if self._telemetry_enabled:
            self._tracer = telemetry.get_tracer("toolbox.mcp.sdk", version.__version__)
            meter = telemetry.get_meter("toolbox.mcp.sdk", version.__version__)
            self._operation_duration_histogram = (
                telemetry.create_operation_duration_histogram(meter)
            )
            self._session_duration_histogram = (
                telemetry.create_session_duration_histogram(meter)
            )
        self._session_start_time: Optional[float] = None

        self._manage_session = session is None
        self._session = session or ClientSession()
        self._init_lock = asyncio.Lock()
        self._init_task: Optional[asyncio.Task] = None

    async def _ensure_initialized(
        self, headers: Optional[Mapping[str, str]] = None
    ) -> None:
        """Ensures the session is initialized before making requests."""
        async with self._init_lock:
            task = self._init_task
            if task is not None and task.done() and not self._session.closed:
                if task.cancelled() or task.exception() is not None:
                    # A failed handshake is not a session. Drop it so this
                    # request starts a new one and can reach the server again.
                    # A closed session cannot be retried, so its error is kept.
                    self._init_task = None
            if self._init_task is None:
                self._init_task = asyncio.create_task(
                    self._initialize_session(headers=headers)
                )
        await asyncio.shield(self._init_task)

    @property
    def base_url(self) -> str:
        return self._mcp_base_url

    def _build_toolset_url(self, toolset_name: Optional[str]) -> str:
        """Returns the MCP endpoint URL for the given toolset.

        Only the characters in `_TOOLSET_NAME_ESCAPES` are percent-encoded. This
        keeps the name a single path segment that cannot escape the MCP endpoint
        path, while all other characters are sent exactly as before.
        """
        if not toolset_name:
            return self._mcp_base_url
        try:
            toolset_name.encode("utf-8")
        except UnicodeEncodeError as e:
            raise ValueError(f"Invalid toolset name: {e}") from e
        if toolset_name in (".", ".."):
            # Dot segments are left unchanged by percent-encoding and would be
            # resolved against the base path during URL normalization.
            raise ValueError(f"Invalid toolset name: '{toolset_name}'")
        parsed = urllib.parse.urlsplit(self._mcp_base_url)
        segment = toolset_name.translate(_TOOLSET_NAME_ESCAPES)
        new_path = parsed.path.rstrip("/") + "/" + segment
        return urllib.parse.urlunsplit(parsed._replace(path=new_path))

    def _raise_for_redirect(self, response: ClientResponse) -> None:
        """Raises an error if the server responded with an HTTP redirect.

        Requests are sent with `allow_redirects=False` so that credentials in
        the request headers and body are never re-sent to another URL. aiohttp
        treats 3xx responses as `ok`, so they must be rejected explicitly.
        """
        if response.status in range(300, 400):
            location = response.headers.get("Location")
            target = f" to {location}" if location else ""
            raise RuntimeError(
                f"Toolbox server responded with HTTP {response.status} redirect"
                f"{target}; automatic redirects are disabled for security. "
                "Configure the client with the final server URL."
            )

    def _process_tool_result_content(
        self, content: list, *, is_error: bool = False
    ) -> str:
        """Processes the tool result content, handling multiple JSON objects.

        If the server marked the result as an error and ``raise_on_error`` is
        set, raises ``ToolInvocationError`` with the text instead of returning it.
        """
        texts = [c.text for c in content if getattr(c, "type", "") == "text"]

        result = "".join(texts) or "null"
        if len(texts) > 1:
            try:
                # Check if all chunks are valid JSON objects (dictionaries)
                if all(isinstance(json.loads(t), dict) for t in texts):
                    result = f"[{','.join(texts)}]"
            except (ValueError, TypeError):
                # Not valid JSON or not objects, fall back to simple concatenation
                pass

        if is_error and self._raise_on_error:
            raise ToolInvocationError(result)

        return result

    def _convert_parameter_schema(
        self, name: str, schema: dict, required_fields: list[str]
    ) -> ParameterSchema:
        """Recursively converts a JSON Schema node to a ParameterSchema."""
        param_type = schema.get("type", "string")
        description = schema.get("description", "")

        # MCP strictly requires standard JSON Schema formatting:
        # https://modelcontextprotocol.io/specification/2025-11-25/server/tools#tool
        # This dictates using `items` for array types (https://json-schema.org/understanding-json-schema/reference/array#items)
        # and `additionalProperties` for maps (https://json-schema.org/understanding-json-schema/reference/object#additionalproperties).
        items_schema: Optional[ParameterSchema] = None
        if param_type == "array" and "items" in schema:
            items_data = schema["items"]

            # For third-party compatibility, skip strict typing if 'items' is a list (Draft 7 tuple validation).
            # Missing 'items' keys default natively to generic lists (list[Any]).
            if isinstance(items_data, dict):
                items_schema = self._convert_parameter_schema("", items_data, [])

        additional_properties: Optional[Union[AdditionalPropertiesSchema, bool]] = None
        if param_type == "object":
            add_props = schema.get("additionalProperties")
            if isinstance(add_props, dict) and "type" in add_props:
                additional_properties = AdditionalPropertiesSchema(
                    type=add_props["type"]
                )
            elif isinstance(add_props, bool):
                additional_properties = add_props

        kwargs = {
            "name": name,
            "type": param_type,
            "description": description,
            "required": name in required_fields if name else True,
            "items": items_schema,
            "additionalProperties": additional_properties,
            # Auth is handled by _convert_tool_schema
        }

        if "default" in schema:
            kwargs["default"] = schema["default"]

        return ParameterSchema(**kwargs)

    def _convert_tool_schema(self, tool_data: dict) -> ToolSchema:
        """
        Safely converts the raw tool dictionary from the server into a ToolSchema object,
        robustly handling optional authentication metadata.
        """
        param_auth = None
        invoke_auth = []

        if "_meta" in tool_data and isinstance(tool_data["_meta"], dict):
            meta = tool_data["_meta"]

            is_2026_or_newer = Protocol._is_version_at_least(
                self._protocol_version,
                Protocol.MCP_v20260728.value,
            )
            if is_2026_or_newer:
                if "com.google.cloud/authParam" in meta and isinstance(
                    meta["com.google.cloud/authParam"], dict
                ):
                    param_auth = meta["com.google.cloud/authParam"]
                if "com.google.cloud/authInvoke" in meta and isinstance(
                    meta["com.google.cloud/authInvoke"], list
                ):
                    invoke_auth = meta["com.google.cloud/authInvoke"]
            else:
                if "toolbox/authParam" in meta and isinstance(
                    meta["toolbox/authParam"], dict
                ):
                    param_auth = meta["toolbox/authParam"]
                if "toolbox/authInvoke" in meta and isinstance(
                    meta["toolbox/authInvoke"], list
                ):
                    invoke_auth = meta["toolbox/authInvoke"]

        parameters = []
        input_schema = tool_data.get("inputSchema", {})
        properties = input_schema.get("properties", {})
        required = input_schema.get("required", [])

        for name, schema in properties.items():
            param_schema = self._convert_parameter_schema(name, schema, required)

            if param_auth and name in param_auth:
                param_schema.authSources = param_auth[name]

            parameters.append(param_schema)

        secure_parameters = []
        secure_input_schema = tool_data.get("secureInputSchema")
        if isinstance(secure_input_schema, dict):
            sec_properties = secure_input_schema.get("properties", {})
            sec_required = secure_input_schema.get("required", [])
            for name, schema in sec_properties.items():
                param_schema = self._convert_parameter_schema(
                    name, schema, sec_required
                )
                secure_parameters.append(param_schema)

        return ToolSchema(
            description=tool_data.get("description") or "",
            parameters=parameters,
            secure_parameters=secure_parameters,
            authRequired=invoke_auth,
        )

    def _build_telemetry_payload(
        self,
        telemetry_attributes: Optional[TelemetryAttributes] = None,
    ) -> Optional[dict[str, Any]]:
        """Builds the telemetry payload dict from TelemetryAttributes.

        Returns None if no telemetry_attributes are provided OR if the
        user-supplied attrs have no fields set (all fields default to
        None or coerced from empty strings). When telemetry is enabled,
        callers should also set these as span attributes.

        Per-call user-supplied fields use TelemetryAttributes' aliased
        serialization; client.name/client.version are merged in from
        transport state only when at least one user field is set.
        """
        if telemetry_attributes is None:
            return None
        user_payload = telemetry_attributes.model_dump(by_alias=True, exclude_none=True)
        if not user_payload:
            return None
        payload: dict[str, Any] = {
            "client.name": self._client_name or "toolbox-core-python",
            "client.version": self._client_version or version.__version__,
        }
        payload.update(user_payload)
        return payload

    async def close(self):
        async with self._init_lock:
            if self._init_task:
                try:
                    await self._init_task
                except (asyncio.CancelledError, Exception):
                    # If initialization failed, we can still try to close.
                    pass
        if self._manage_session and self._session and not self._session.closed:
            await self._session.close()

    @abstractmethod
    async def _initialize_session(
        self, headers: Optional[Mapping[str, str]] = None
    ) -> None:
        """Initializes the MCP session."""
        pass
