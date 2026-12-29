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
import inspect
import warnings
from typing import (
    Any,
    Awaitable,
    Callable,
    Iterable,
    Mapping,
    Optional,
    Sequence,
    Type,
    Union,
    cast,
)

from pydantic import BaseModel, Field, create_model

from toolbox_core.protocol import ParameterSchema


def create_func_docstring(description: str, params: Sequence[ParameterSchema]) -> str:
    """Convert tool description and params into its function docstring"""
    docstring = description.rstrip()

    if not params:
        return docstring

    docstring += "\n\nArgs:"

    for p in params:
        annotation = p.to_param().annotation

        param_desc = p.description.strip() if p.description else ""

        docstring += f"\n    {p.name} ({getattr(annotation, '__name__', str(annotation))}): {param_desc}"
    return docstring


def warn_if_http_and_headers(url: str, headers: Mapping[str, Any] | None) -> None:
    """Logs a warning if the url uses HTTP and sensitive headers are present."""
    if url.lower().startswith("http://") and headers:
        warnings.warn(
            "This connection is using HTTP. To prevent credential exposure, please ensure all communication is sent over HTTPS."
        )


def identify_auth_requirements(
    req_authn_params: Mapping[str, list[str]],
    req_authz_tokens: Sequence[str],
    auth_service_names: Iterable[str],
) -> tuple[dict[str, list[str]], list[str], set[str]]:
    """
    Identifies authentication parameters and authorization tokens that are still
    required because they are not covered by the provided `auth_service_names`.
    Also returns a set of all authentication/authorization services from
    `auth_service_names` that were found to be matching.

    Args:
        req_authn_params: A mapping of parameter names to lists of required
            authentication services for those parameters.
        req_authz_tokens: A list of strings representing all authorization
            tokens that are required to invoke the current tool.
        auth_service_names: An iterable of authentication/authorization service
            names for which token getters are available.

    Returns:
        A tuple containing:
            - required_authn_params: A new dictionary representing the subset of
              required authentication parameters that are not covered by the
              provided `auth_service_names`.
            - required_authz_tokens: A list of required authorization tokens if
              no service name in `auth_service_names` matches any token in
              `req_authz_tokens`. If any match is found, this list is empty.
            - used_services: A set of service names from `auth_service_names`
              that were found to satisfy at least one authentication parameter's
              requirements or matched one of the `req_authz_tokens`.
    """
    required_authn_params: dict[str, list[str]] = {}
    used_services: set[str] = set()

    # find which of the required authn params are covered by available services.
    for param, services in req_authn_params.items():
        # if we don't have a token_getter for any of the services required by the param,
        # the param is still required
        matched_authn_services = [s for s in services if s in auth_service_names]

        if matched_authn_services:
            used_services.update(matched_authn_services)
        else:
            required_authn_params[param] = services

    # find which of the required authz tokens are covered by available services.
    matched_authz_services = [s for s in auth_service_names if s in req_authz_tokens]
    required_authz_tokens: list[str] = []

    # If a match is found, authorization is met (no remaining required tokens).
    # Otherwise, all `req_authz_tokens` are still required. (Handles empty
    # `req_authz_tokens` correctly, resulting in no required tokens).
    if matched_authz_services:
        used_services.update(matched_authz_services)
    else:
        required_authz_tokens = list(req_authz_tokens)

    return required_authn_params, required_authz_tokens, used_services


class _AliasedParamsModel(BaseModel):
    """
    Base for the parameter model of a tool with a name such as `_id`. Pydantic
    does not allow a field to start with an underscore, so the field is stored
    under another name, and is still read and dumped under the parameter's own.
    """

    def model_dump(self, **kwargs: Any) -> dict[str, Any]:
        kwargs.setdefault("by_alias", True)
        return super().model_dump(**kwargs)

    def __getattr__(self, name: str) -> Any:
        for field_name, field in type(self).model_fields.items():
            if field.alias == name:
                return getattr(self, field_name)
        return super().__getattr__(name)  # type: ignore[misc]


def params_to_pydantic_model(
    tool_name: str, params: Sequence[ParameterSchema]
) -> Type[BaseModel]:
    """Converts the given parameters to a Pydantic BaseModel class."""
    field_definitions = {}
    taken = {p.name for p in params}
    base: Optional[Type[BaseModel]] = None
    for field in params:
        # Determine the default value based on the 'required' flag and the 'default' field.
        # '...' (Ellipsis) signifies a required field in Pydantic.
        # If a default value is provided in the schema, it should be used.
        default_value = ... if field.required else None
        if field.has_default:
            default_value = field.default

        field_name, alias = field.name, None
        if field.name.startswith("_"):
            base = _AliasedParamsModel
            field_name, alias = f"param_{field.name.lstrip('_')}", field.name
            while field_name in taken:
                field_name += "_"
            taken.add(field_name)

        field_definitions[field_name] = cast(
            Any,
            (
                field.to_param().annotation,
                Field(
                    description=field.description,
                    default=default_value,
                    alias=alias,
                ),
            ),
        )
    return create_model(tool_name, __base__=base, **field_definitions)


async def resolve_value(
    source: Union[Callable[[], Any], Callable[[], Awaitable[Any]], Any],
) -> Any:
    """
    Asynchronously or synchronously resolves a given source to its value.

    If the `source` is a coroutine function, it will be awaited.
    If the `source` is a regular callable, it will be called.
    Otherwise (if it's not a callable), the `source` itself is returned directly.

    Args:
        source: The value, a callable returning a value, or a callable
                returning an awaitable value.

    Returns:
        The resolved value.
    """

    if asyncio.iscoroutinefunction(source):
        return await source()
    elif callable(source):
        res = source()
        if inspect.isawaitable(res):
            return await res
        return res
    return source


def validate_unused_requirements(
    provided_auth_keys: set[str],
    provided_bound_keys: set[str],
    used_auth_keys: set[str],
    used_bound_keys: set[str],
    name: str,
    is_toolset: bool = False,
    target_type: str | None = None,
    provided_secure_keys: Optional[set[str]] = None,
    used_secure_keys: Optional[set[str]] = None,
) -> None:
    """
    Validates that no provided authentication tokens, bound parameters, or secure parameters went unused.
    Raises a ValueError if any unused requirements are found, formatted appropriately
    for either a single tool or a full toolset.
    """
    unused_auth = provided_auth_keys - used_auth_keys
    unused_bound = provided_bound_keys - used_bound_keys
    unused_secure = (provided_secure_keys or set()) - (used_secure_keys or set())

    if unused_auth or unused_bound or unused_secure:
        error_messages = []
        if unused_auth:
            if is_toolset:
                error_messages.append(
                    f"unused auth tokens could not be applied to any tool: {', '.join(sorted(unused_auth))}"
                )
            else:
                error_messages.append(
                    f"unused auth tokens: {', '.join(sorted(unused_auth))}"
                )
        if unused_bound:
            if is_toolset:
                error_messages.append(
                    f"unused bound parameters could not be applied to any tool: {', '.join(sorted(unused_bound))}"
                )
            else:
                error_messages.append(
                    f"unused bound parameters: {', '.join(sorted(unused_bound))}"
                )
        if unused_secure:
            if is_toolset:
                error_messages.append(
                    f"unused secure parameters could not be applied to any tool: {', '.join(sorted(unused_secure))}"
                )
            else:
                error_messages.append(
                    f"unused secure parameters: {', '.join(sorted(unused_secure))}"
                )

        final_target_type = (
            target_type if target_type else ("toolset" if is_toolset else "tool")
        )
        raise ValueError(
            f"Validation failed for {final_target_type} '{name}': {'; '.join(error_messages)}."
        )
