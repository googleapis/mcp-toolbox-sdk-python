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
import logging
import warnings
from collections import Counter
from types import MappingProxyType
from typing import Any, Awaitable, Callable, Mapping, Optional, Union

from aiohttp import ClientSession
from deprecated import deprecated

from toolbox_core.exceptions import ProtocolNegotiationError

from . import version
from .itransport import ITransport
from .mcp_transport import (
    McpHttpTransportV20241105,
    McpHttpTransportV20250326,
    McpHttpTransportV20250618,
    McpHttpTransportV20251125,
    McpHttpTransportV20260728,
)
from .protocol import Protocol, ToolSchema
from .tool import ToolboxTool
from .utils import (
    identify_auth_requirements,
    resolve_value,
    validate_unused_requirements,
    warn_if_http_and_headers,
)


class _McpTransportProxy(ITransport):
    """A proxy transport that transparently handles protocol fallback negotiation."""

    def __init__(
        self,
        url: str,
        session: Optional[ClientSession],
        protocol: Protocol,
        client_name: Optional[str],
        client_version: Optional[str],
        telemetry_enabled: bool,
        supported_protocols: Optional[list[str]] = None,
    ):
        self._url = url
        self._session = session
        self._client_name = client_name
        self._client_version = client_version
        self._telemetry_enabled = telemetry_enabled
        self._supported_protocols = supported_protocols
        self._active_transport = self._create_transport(protocol)
        self._in_flight: Counter[ITransport] = Counter()
        self._closed = False

    def _create_transport(self, protocol: Protocol) -> ITransport:
        self._current_protocol = protocol
        match protocol:
            case Protocol.MCP_v20260728:
                return McpHttpTransportV20260728(
                    self._url,
                    self._session,
                    protocol,
                    self._client_name,
                    self._client_version,
                    telemetry_enabled=self._telemetry_enabled,
                    supported_protocols=self._supported_protocols,
                )
            case Protocol.MCP_v20251125:
                return McpHttpTransportV20251125(
                    self._url,
                    self._session,
                    protocol,
                    self._client_name,
                    self._client_version,
                    telemetry_enabled=self._telemetry_enabled,
                    supported_protocols=self._supported_protocols,
                )
            case Protocol.MCP_v20250618:
                return McpHttpTransportV20250618(
                    self._url,
                    self._session,
                    protocol,
                    self._client_name,
                    self._client_version,
                    telemetry_enabled=self._telemetry_enabled,
                    supported_protocols=self._supported_protocols,
                )
            case Protocol.MCP_v20250326:
                return McpHttpTransportV20250326(
                    self._url,
                    self._session,
                    protocol,
                    self._client_name,
                    self._client_version,
                    telemetry_enabled=self._telemetry_enabled,
                    supported_protocols=self._supported_protocols,
                )
            case Protocol.MCP_v20241105:
                return McpHttpTransportV20241105(
                    self._url,
                    self._session,
                    protocol,
                    self._client_name,
                    self._client_version,
                    telemetry_enabled=self._telemetry_enabled,
                    supported_protocols=self._supported_protocols,
                )
            case _:
                raise ValueError(f"Unsupported MCP protocol version: {protocol}")

    @property
    def base_url(self) -> str:
        return self._active_transport.base_url

    @property
    def _protocol_version(self) -> str:
        # We must expose this for tests asserting the current protocol version.
        if hasattr(self, "_current_protocol") and self._current_protocol:
            return self._current_protocol.value
        return str(getattr(self._active_transport, "_protocol_version", ""))

    async def _execute_with_fallback(
        self, method_name: str, *args: Any, **kwargs: Any
    ) -> Any:
        error: Optional[ProtocolNegotiationError] = None
        # Once the proxy is closed, a rejected request is not retried.
        while error is None or not self._closed:
            transport = self._active_transport
            self._in_flight[transport] += 1
            try:
                return await getattr(transport, method_name)(*args, **kwargs)
            except ProtocolNegotiationError as e:
                error = e
                if self._closed or self._active_transport is not transport:
                    # Closed, or a concurrent request already switched the protocol.
                    continue

                server_version = e.negotiated_version
                all_versions = Protocol.get_supported_mcp_versions()

                try:
                    server_idx = all_versions.index(server_version)
                except ValueError:
                    raise RuntimeError(
                        f"Server returned unknown protocol version: {server_version}"
                    )

                # Artificial Array: Server supports this version and all older ones
                server_supported = all_versions[server_idx:]

                if self._supported_protocols:
                    client_supported = self._supported_protocols
                    mutually_supported = [
                        v for v in client_supported if v in server_supported
                    ]
                    if mutually_supported:
                        fallback_protocol = Protocol(mutually_supported[0])
                    else:
                        raise RuntimeError(
                            "No mutually supported protocol version. "
                            f"Client supports: {client_supported}, "
                            f"Server supports (and older): {server_version}"
                        )
                else:
                    fallback_protocol = Protocol(server_version)

                if fallback_protocol.value == self._protocol_version:
                    raise e

                logging.warning(
                    f"Protocol fallback required. Switching from "
                    f"{self._protocol_version} to {fallback_protocol.value}"
                )
                self._active_transport = self._create_transport(fallback_protocol)
            finally:
                self._in_flight[transport] -= 1
                if not self._in_flight[transport]:
                    del self._in_flight[transport]
                    # The last request on a replaced transport closes it.
                    if transport is not self._active_transport and not self._closed:
                        await transport.close()
        raise error

    async def tool_get(self, *args: Any, **kwargs: Any) -> Any:
        return await self._execute_with_fallback("tool_get", *args, **kwargs)

    async def tools_list(self, *args: Any, **kwargs: Any) -> Any:
        return await self._execute_with_fallback("tools_list", *args, **kwargs)

    async def tool_invoke(self, *args: Any, **kwargs: Any) -> Any:
        return await self._execute_with_fallback("tool_invoke", *args, **kwargs)

    async def close(self) -> None:
        self._closed = True
        transports = {self._active_transport, *self._in_flight}
        await asyncio.gather(*(transport.close() for transport in transports))


class ToolboxClient:
    """
    An asynchronous client for interacting with a Toolbox service.

    Provides methods to discover and load tools defined by a remote Toolbox
    service endpoint. It manages an underlying `aiohttp.ClientSession`, if one
    is not provided.
    """

    __transport: ITransport

    def __init__(
        self,
        url: str,
        session: Optional[ClientSession] = None,
        client_headers: Optional[
            Mapping[str, Union[Callable[[], str], Callable[[], Awaitable[str]], str]]
        ] = None,
        protocol: Union[Protocol, list[Protocol], list[str]] = Protocol.MCP,
        client_name: Optional[str] = None,
        client_version: Optional[str] = None,
        telemetry_enabled: bool = False,
    ):
        """
        Initializes the ToolboxClient.

        Args:
            url: The base URL for the Toolbox service API (e.g., "http://localhost:5000").
            session: An optional existing `aiohttp.ClientSession` to use.
                If None (default), a new session is created internally. Note that
                if a session is provided, its lifecycle (including closing)
                should typically be managed externally.
            client_headers: Headers to include in each request sent through this
            client.
            protocol: The communication protocol to use. Can be a single version or a list of versions.
                If no version is given, the latest version is tried for.
                If a single version is given, then that version is tried for, followed by newest mutually supported version.
                If a list of versions is provided (e.g. [Protocol.MCP_LATEST, "2025-11-25"]), negotiation is restricted to those versions, and the newest mutually supported version in that range is tried for.
            client_name: Optional client name for identification.
            client_version: Optional client version for identification.
            telemetry_enabled: Whether to enable OpenTelemetry tracing and metrics. (Default: False)
        """

        if isinstance(protocol, list):
            if not protocol:
                raise ValueError("protocol list cannot be empty")
            user_protocols = [
                p.value if isinstance(p, Protocol) else str(p) for p in protocol
            ]

            supported_mcp_versions = Protocol.get_supported_mcp_versions()
            unrecognized = [
                p for p in user_protocols if p not in supported_mcp_versions
            ]
            if unrecognized:
                logging.warning(
                    f"Ignoring unrecognized protocol version(s) in request list: {unrecognized}. "
                    f"Supported versions: {supported_mcp_versions}"
                )

            user_protocols_set = set(user_protocols)
            # Intersect with the globally sorted list to strictly enforce newest-to-oldest ordering
            supported_protocols = [
                v for v in supported_mcp_versions if v in user_protocols_set
            ]
            if not supported_protocols:
                raise ValueError(
                    f"No supported protocol version found in '{user_protocols}'. "
                    f"Must include at least one of: {supported_mcp_versions}"
                )
            initial_protocol = Protocol(supported_protocols[0])
        else:
            supported_protocols = None
            initial_protocol = protocol

        self.__transport = _McpTransportProxy(
            url,
            session,
            initial_protocol,
            client_name,
            client_version,
            telemetry_enabled,
            supported_protocols,
        )

        self.__client_headers = client_headers if client_headers is not None else {}
        warn_if_http_and_headers(url, self.__client_headers)

    def __parse_tool(
        self,
        name: str,
        schema: ToolSchema,
        auth_token_getters: Mapping[
            str, Union[Callable[[], str], Callable[[], Awaitable[str]]]
        ],
        all_bound_params: Mapping[
            str, Union[Callable[[], Any], Callable[[], Awaitable[Any]], Any]
        ],
        client_headers: Mapping[
            str, Union[Callable[[], str], Callable[[], Awaitable[str]], str]
        ],
        secure_params: Mapping[
            str, Union[Callable[[], Any], Callable[[], Awaitable[Any]], Any]
        ] = {},
    ) -> tuple[ToolboxTool, set[str], set[str], set[str]]:
        """Internal helper to create a callable tool from its schema."""
        # sort into reg, authn, and bound params
        params = []
        authn_params: dict[str, list[str]] = {}
        bound_params: dict[
            str, Union[Callable[[], Any], Callable[[], Awaitable[Any]], Any]
        ] = {}
        for p in schema.parameters:
            if p.authSources:  # authn parameter
                authn_params[p.name] = p.authSources
            elif p.name in all_bound_params:  # bound parameter
                bound_params[p.name] = all_bound_params[p.name]
            else:  # regular parameter
                params.append(p)

        remaining_secure_params = []
        bound_sec_params: dict[
            str, Union[Callable[[], Any], Callable[[], Awaitable[Any]], Any]
        ] = {}
        for sp in schema.secure_parameters:
            if sp.name in secure_params:
                bound_sec_params[sp.name] = secure_params[sp.name]
            else:
                remaining_secure_params.append(sp)
        used_secure_keys = set(bound_sec_params.keys())

        authn_params, authz_tokens, used_auth_keys = identify_auth_requirements(
            authn_params,
            schema.authRequired,
            auth_token_getters.keys(),
        )

        tool = ToolboxTool(
            transport=self.__transport,
            name=name,
            description=schema.description,
            # create a read-only values to prevent mutation
            params=tuple(params),
            required_authn_params=MappingProxyType(authn_params),
            required_authz_tokens=authz_tokens,
            auth_service_token_getters=MappingProxyType(auth_token_getters),
            bound_params=MappingProxyType(bound_params),
            client_headers=MappingProxyType(client_headers),
            secure_params=tuple(remaining_secure_params),
            bound_secure_params=MappingProxyType(bound_sec_params),
        )

        used_bound_keys = set(bound_params.keys())

        return tool, used_auth_keys, used_bound_keys, used_secure_keys

    async def __aenter__(self):
        """
        Enter the runtime context related to this client instance.

        Allows the client to be used as an asynchronous context manager
        (e.g., `async with ToolboxClient(...) as client:`).

        Returns:
            self: The client instance itself.
        """
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """
        Exit the runtime context and close the internally managed session.

        Allows the client to be used as an asynchronous context manager
        (e.g., `async with ToolboxClient(...) as client:`).
        """
        await self.close()

    async def close(self):
        """
        Asynchronously closes the underlying client session. Doing so will cause
        any tools created by this Client to cease to function.

        If the session was provided externally during initialization, the caller
        is responsible for its lifecycle.
        """
        await self.__transport.close()

    async def load_tool(
        self,
        name: str,
        auth_token_getters: Mapping[
            str, Union[Callable[[], str], Callable[[], Awaitable[str]]]
        ] = {},
        bound_params: Mapping[
            str, Union[Callable[[], Any], Callable[[], Awaitable[Any]], Any]
        ] = {},
        secure_params: Mapping[
            str, Union[Callable[[], Any], Callable[[], Awaitable[Any]], Any]
        ] = {},
    ) -> ToolboxTool:
        """
        Asynchronously loads a tool from the server.

        Retrieves the schema for the specified tool from the Toolbox server and
        returns a callable object (`ToolboxTool`) that can be used to invoke the
        tool remotely.

        Args:
            name: The unique name or identifier of the tool to load.
            auth_token_getters: A mapping of authentication service names to
                callables that return the corresponding authentication token.
            bound_params: A mapping of parameter names to bind to specific values or
                callables that are called to produce values as needed.
            secure_params: A mapping of secure parameter names to bind to specific
                values or callables.

        Returns:
            ToolboxTool: A callable object representing the loaded tool, ready
                for execution. The specific arguments and behavior of the callable
                depend on the tool itself.

        Raises:
            ValueError: If the loaded tool instance fails to utilize at least
                one provided parameter, auth token, or secure parameter (if any provided).
        """
        # Resolve client headers
        resolved_headers = {
            name: await resolve_value(val)
            for name, val in self.__client_headers.items()
        }

        warn_if_http_and_headers(self.__transport.base_url, auth_token_getters)

        manifest = await self.__transport.tool_get(name, resolved_headers)

        # parse the provided definition to a tool
        if name not in manifest.tools:
            # TODO: Better exception
            raise ValueError(f"Tool '{name}' not found!")
        tool, used_auth_keys, used_bound_keys, used_secure_keys = self.__parse_tool(
            name,
            manifest.tools[name],
            auth_token_getters,
            bound_params,
            self.__client_headers,
            secure_params,
        )

        provided_auth_keys = set(auth_token_getters.keys())
        provided_bound_keys = set(bound_params.keys())
        provided_secure_keys = set(secure_params.keys())

        validate_unused_requirements(
            provided_auth_keys,
            provided_bound_keys,
            used_auth_keys,
            used_bound_keys,
            name,
            is_toolset=False,
            provided_secure_keys=provided_secure_keys,
            used_secure_keys=used_secure_keys,
        )

        return tool

    async def load_toolset(
        self,
        name: Optional[str] = None,
        auth_token_getters: Mapping[
            str, Union[Callable[[], str], Callable[[], Awaitable[str]]]
        ] = {},
        bound_params: Mapping[
            str, Union[Callable[[], Any], Callable[[], Awaitable[Any]], Any]
        ] = {},
        strict: bool = False,
        secure_params: Mapping[
            str, Union[Callable[[], Any], Callable[[], Awaitable[Any]], Any]
        ] = {},
    ) -> list[ToolboxTool]:
        """
        Asynchronously fetches a toolset and loads all tools defined within it.

        Args:
            name: Name of the toolset to load. If None, loads the default toolset.
            auth_token_getters: A mapping of authentication service names to
                callables that return the corresponding authentication token.
            bound_params: A mapping of parameter names to bind to specific values or
                callables that are called to produce values as needed.
            strict: If True, raises an error if *any* loaded tool instance fails
                to utilize all of the given parameters, auth tokens, or secure parameters (if any
                provided). If False (default), raises an error only if a
                user-provided parameter, auth token, or secure parameter cannot be applied to *any*
                loaded tool across the set.
            secure_params: A mapping of secure parameter names to bind to specific values or
                callables that are called to produce values as needed.

        Returns:
            list[ToolboxTool]: A list of callables, one for each tool defined
            in the toolset.

        Raises:
            ValueError: If validation fails based on the `strict` flag.
        """

        # Resolve client headers
        original_headers = self.__client_headers
        resolved_headers = {
            header_name: await resolve_value(original_headers[header_name])
            for header_name in original_headers
        }

        warn_if_http_and_headers(self.__transport.base_url, auth_token_getters)

        manifest = await self.__transport.tools_list(name, resolved_headers)

        tools: list[ToolboxTool] = []
        overall_used_auth_keys: set[str] = set()
        overall_used_bound_params: set[str] = set()
        overall_used_secure_params: set[str] = set()
        provided_auth_keys = set(auth_token_getters.keys())
        provided_bound_keys = set(bound_params.keys())
        provided_secure_keys = set(secure_params.keys())

        # parse each tool's name and schema into a list of ToolboxTools
        for tool_name, schema in manifest.tools.items():
            tool, used_auth_keys, used_bound_keys, used_secure_keys = self.__parse_tool(
                tool_name,
                schema,
                auth_token_getters,
                bound_params,
                self.__client_headers,
                secure_params,
            )
            tools.append(tool)

            # Track usage for both modes. Skipping this under strict=True left
            # overall-used sets empty and made the final toolset check always fail.
            overall_used_auth_keys.update(used_auth_keys)
            overall_used_bound_params.update(used_bound_keys)
            overall_used_secure_params.update(used_secure_keys)

            if strict:
                validate_unused_requirements(
                    provided_auth_keys,
                    provided_bound_keys,
                    used_auth_keys,
                    used_bound_keys,
                    tool_name,
                    is_toolset=False,
                    provided_secure_keys=provided_secure_keys,
                    used_secure_keys=used_secure_keys,
                )

        validate_unused_requirements(
            provided_auth_keys,
            provided_bound_keys,
            overall_used_auth_keys,
            overall_used_bound_params,
            name or "default",
            is_toolset=True,
            provided_secure_keys=provided_secure_keys,
            used_secure_keys=overall_used_secure_params,
        )

        return tools

    @deprecated(
        "Use the `client_headers` parameter in the ToolboxClient constructor instead."
    )
    def add_headers(
        self,
        headers: Mapping[str, Union[Callable[[], str], Callable[[], Awaitable[str]]]],
    ) -> None:
        """
        Add headers to be included in each request sent through this client.
        Args:
            headers: Headers to include in each request sent through this client.
        Raises:
            ValueError: If any of the headers are already registered in the client.
        """
        existing_headers = self.__client_headers.keys()
        incoming_headers = headers.keys()
        duplicates = existing_headers & incoming_headers
        if duplicates:
            raise ValueError(
                f"Client header(s) `{', '.join(duplicates)}` already registered in the client."
            )

        merged_headers = {**self.__client_headers, **headers}
        self.__client_headers = merged_headers
