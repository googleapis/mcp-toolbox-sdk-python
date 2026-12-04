# Copyright 2024 Google LLC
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

from asyncio import to_thread
from typing import Any, Awaitable, Callable, Mapping, Optional, Sequence, Union
from warnings import warn

from toolbox_core.protocol import Protocol, TelemetryAttributes
from toolbox_core.sync_client import ToolboxSyncClient as ToolboxCoreSyncClient

from .tools import ToolboxTool
from .version import __version__


class ToolboxClient:

    def __init__(
        self,
        url: str,
        client_headers: Optional[
            Mapping[str, Union[Callable[[], str], Callable[[], Awaitable[str]], str]]
        ] = None,
        protocol: Union[Protocol, list[Protocol], list[str]] = Protocol.MCP,
        telemetry_enabled: bool = False,
    ) -> None:
        """
        Initializes the ToolboxClient for the Toolbox service at the given URL.

        Args:
            url: The base URL of the Toolbox service.
            telemetry_enabled: Whether to enable OpenTelemetry tracing and metrics. (Default: False)
        """
        self.__core_client = ToolboxCoreSyncClient(
            url=url,
            client_headers=client_headers,
            protocol=protocol,
            client_name="toolbox-langchain-python",
            client_version=__version__,
            telemetry_enabled=telemetry_enabled,
        )

    def get_toolsets(self) -> list[str]:
        """Return the names of the toolsets configured on the server."""
        return self.__core_client.get_toolsets()

    async def aget_toolsets(self) -> list[str]:
        """Return the names of the toolsets configured on the server asynchronously."""
        return await to_thread(self.get_toolsets)

    async def aload_tool(
        self,
        tool_name: str,
        auth_token_getters: dict[str, Callable[[], str]] = {},
        auth_tokens: Optional[dict[str, Callable[[], str]]] = None,
        auth_headers: Optional[dict[str, Callable[[], str]]] = None,
        bound_params: dict[str, Union[Any, Callable[[], Any]]] = {},
        telemetry_attributes: Optional[TelemetryAttributes] = None,
        secure_params: dict[str, Union[Any, Callable[[], Any]]] = {},
    ) -> ToolboxTool:
        """
        Loads the tool with the given tool name from the Toolbox service.

        Args:
            tool_name: The name of the tool to load.
            auth_token_getters: An optional mapping of authentication source
                names to functions that retrieve ID tokens.
            auth_tokens: Deprecated. Use `auth_token_getters` instead.
            auth_headers: Deprecated. Use `auth_token_getters` instead.
            bound_params: An optional mapping of parameter names to their
                bound values.
            telemetry_attributes: Optional telemetry attributes (model, user
                id, agent id) sent to the server with every tool invocation.
            secure_params: An optional mapping of secure parameter names to their
                bound values.

        Returns:
            A tool loaded from the Toolbox.
        """
        if auth_tokens:
            if auth_token_getters:
                warn(
                    "Both `auth_token_getters` and `auth_tokens` are provided. `auth_tokens` is deprecated, and `auth_token_getters` will be used.",
                    DeprecationWarning,
                )
            else:
                warn(
                    "Argument `auth_tokens` is deprecated. Use `auth_token_getters` instead.",
                    DeprecationWarning,
                )
                auth_token_getters = auth_tokens

        if auth_headers:
            if auth_token_getters:
                warn(
                    "Both `auth_token_getters` and `auth_headers` are provided. `auth_headers` is deprecated, and `auth_token_getters` will be used.",
                    DeprecationWarning,
                )
            else:
                warn(
                    "Argument `auth_headers` is deprecated. Use `auth_token_getters` instead.",
                    DeprecationWarning,
                )
                auth_token_getters = auth_headers

        kwargs: dict[str, Any] = {}
        if secure_params:
            kwargs["secure_params"] = secure_params

        core_tool = await to_thread(
            self.__core_client.load_tool,
            name=tool_name,
            auth_token_getters=auth_token_getters,
            bound_params=bound_params,
            **kwargs,
        )
        if telemetry_attributes is not None:
            core_tool = core_tool.add_telemetry_attributes(telemetry_attributes)
        return ToolboxTool(core_tool=core_tool)

    async def aload_toolset(
        self,
        toolset_name: Optional[str] = None,
        auth_token_getters: dict[str, Callable[[], str]] = {},
        auth_tokens: Optional[dict[str, Callable[[], str]]] = None,
        auth_headers: Optional[dict[str, Callable[[], str]]] = None,
        bound_params: dict[str, Union[Any, Callable[[], Any]]] = {},
        strict: bool = False,
        telemetry_attributes: Optional[TelemetryAttributes] = None,
        secure_params: dict[str, Union[Any, Callable[[], Any]]] = {},
    ) -> list[ToolboxTool]:
        """
        Loads tools from the Toolbox service, optionally filtered by toolset
        name.

        Args:
            toolset_name: The name of the toolset to load. If not provided,
                all tools are loaded.
            auth_token_getters: An optional mapping of authentication source
                names to functions that retrieve ID tokens.
            auth_tokens: Deprecated. Use `auth_token_getters` instead.
            auth_headers: Deprecated. Use `auth_token_getters` instead.
            bound_params: An optional mapping of parameter names to their
                bound values.
            strict: If True, raises an error if *any* loaded tool instance fails
                to utilize all of the given parameters, auth tokens, or secure parameters (if any
                provided). If False (default), raises an error only if a
                user-provided parameter, auth token, or secure parameter cannot be applied to *any*
                loaded tool across the set.
            telemetry_attributes: Optional telemetry attributes (model, user
                id, agent id) sent to the server with every tool invocation.
            secure_params: An optional mapping of secure parameter names to their
                bound values.

        Returns:
            A list of all tools loaded from the Toolbox.
        """
        if auth_tokens:
            if auth_token_getters:
                warn(
                    "Both `auth_token_getters` and `auth_tokens` are provided. `auth_tokens` is deprecated, and `auth_token_getters` will be used.",
                    DeprecationWarning,
                )
            else:
                warn(
                    "Argument `auth_tokens` is deprecated. Use `auth_token_getters` instead.",
                    DeprecationWarning,
                )
                auth_token_getters = auth_tokens

        if auth_headers:
            if auth_token_getters:
                warn(
                    "Both `auth_token_getters` and `auth_headers` are provided. `auth_headers` is deprecated, and `auth_token_getters` will be used.",
                    DeprecationWarning,
                )
            else:
                warn(
                    "Argument `auth_headers` is deprecated. Use `auth_token_getters` instead.",
                    DeprecationWarning,
                )
                auth_token_getters = auth_headers

        kwargs: dict[str, Any] = {}
        if secure_params:
            kwargs["secure_params"] = secure_params

        core_tools = await to_thread(
            self.__core_client.load_toolset,
            name=toolset_name,
            auth_token_getters=auth_token_getters,
            bound_params=bound_params,
            strict=strict,
            **kwargs,
        )

        tools = []
        for core_tool in core_tools:
            if telemetry_attributes is not None:
                core_tool = core_tool.add_telemetry_attributes(telemetry_attributes)
            tools.append(ToolboxTool(core_tool=core_tool))
        return tools

    def load_tool(
        self,
        tool_name: str,
        auth_token_getters: dict[str, Callable[[], str]] = {},
        auth_tokens: Optional[dict[str, Callable[[], str]]] = None,
        auth_headers: Optional[dict[str, Callable[[], str]]] = None,
        bound_params: dict[str, Union[Any, Callable[[], Any]]] = {},
        telemetry_attributes: Optional[TelemetryAttributes] = None,
        secure_params: dict[str, Union[Any, Callable[[], Any]]] = {},
    ) -> ToolboxTool:
        """
        Loads the tool with the given tool name from the Toolbox service.

        Args:
            tool_name: The name of the tool to load.
            auth_token_getters: An optional mapping of authentication source
                names to functions that retrieve ID tokens.
            auth_tokens: Deprecated. Use `auth_token_getters` instead.
            auth_headers: Deprecated. Use `auth_token_getters` instead.
            bound_params: An optional mapping of parameter names to their
                bound values.
            telemetry_attributes: Optional telemetry attributes (model, user
                id, agent id) sent to the server with every tool invocation.
            secure_params: An optional mapping of secure parameter names to their
                bound values.

        Returns:
            A tool loaded from the Toolbox.
        """
        if auth_tokens:
            if auth_token_getters:
                warn(
                    "Both `auth_token_getters` and `auth_tokens` are provided. `auth_tokens` is deprecated, and `auth_token_getters` will be used.",
                    DeprecationWarning,
                )
            else:
                warn(
                    "Argument `auth_tokens` is deprecated. Use `auth_token_getters` instead.",
                    DeprecationWarning,
                )
                auth_token_getters = auth_tokens

        if auth_headers:
            if auth_token_getters:
                warn(
                    "Both `auth_token_getters` and `auth_headers` are provided. `auth_headers` is deprecated, and `auth_token_getters` will be used.",
                    DeprecationWarning,
                )
            else:
                warn(
                    "Argument `auth_headers` is deprecated. Use `auth_token_getters` instead.",
                    DeprecationWarning,
                )
                auth_token_getters = auth_headers

        kwargs: dict[str, Any] = {}
        if secure_params:
            kwargs["secure_params"] = secure_params

        core_sync_tool = self.__core_client.load_tool(
            name=tool_name,
            auth_token_getters=auth_token_getters,
            bound_params=bound_params,
            **kwargs,
        )
        if telemetry_attributes is not None:
            core_sync_tool = core_sync_tool.add_telemetry_attributes(
                telemetry_attributes
            )
        return ToolboxTool(core_tool=core_sync_tool)

    def load_toolset(
        self,
        toolset_name: Optional[str] = None,
        auth_token_getters: dict[str, Callable[[], str]] = {},
        auth_tokens: Optional[dict[str, Callable[[], str]]] = None,
        auth_headers: Optional[dict[str, Callable[[], str]]] = None,
        bound_params: dict[str, Union[Any, Callable[[], Any]]] = {},
        strict: bool = False,
        telemetry_attributes: Optional[TelemetryAttributes] = None,
        secure_params: dict[str, Union[Any, Callable[[], Any]]] = {},
    ) -> list[ToolboxTool]:
        """
        Loads tools from the Toolbox service, optionally filtered by toolset
        name.

        Args:
            toolset_name: The name of the toolset to load. If not provided,
                all tools are loaded.
            auth_token_getters: An optional mapping of authentication source
                names to functions that retrieve ID tokens.
            auth_tokens: Deprecated. Use `auth_token_getters` instead.
            auth_headers: Deprecated. Use `auth_token_getters` instead.
            bound_params: An optional mapping of parameter names to their
                bound values.
            strict: If True, raises an error if *any* loaded tool instance fails
                to utilize all of the given parameters, auth tokens, or secure parameters (if any
                provided). If False (default), raises an error only if a
                user-provided parameter, auth token, or secure parameter cannot be applied to *any*
                loaded tool across the set.
            telemetry_attributes: Optional telemetry attributes (model, user
                id, agent id) sent to the server with every tool invocation.
            secure_params: An optional mapping of secure parameter names to their
                bound values.

        Returns:
            A list of all tools loaded from the Toolbox.
        """
        if auth_tokens:
            if auth_token_getters:
                warn(
                    "Both `auth_token_getters` and `auth_tokens` are provided. `auth_tokens` is deprecated, and `auth_token_getters` will be used.",
                    DeprecationWarning,
                )
            else:
                warn(
                    "Argument `auth_tokens` is deprecated. Use `auth_token_getters` instead.",
                    DeprecationWarning,
                )
                auth_token_getters = auth_tokens

        if auth_headers:
            if auth_token_getters:
                warn(
                    "Both `auth_token_getters` and `auth_headers` are provided. `auth_headers` is deprecated, and `auth_token_getters` will be used.",
                    DeprecationWarning,
                )
            else:
                warn(
                    "Argument `auth_headers` is deprecated. Use `auth_token_getters` instead.",
                    DeprecationWarning,
                )
                auth_token_getters = auth_headers

        kwargs: dict[str, Any] = {}
        if secure_params:
            kwargs["secure_params"] = secure_params

        core_sync_tools = self.__core_client.load_toolset(
            name=toolset_name,
            auth_token_getters=auth_token_getters,
            bound_params=bound_params,
            strict=strict,
            **kwargs,
        )

        tools = []
        for core_sync_tool in core_sync_tools:
            if telemetry_attributes is not None:
                core_sync_tool = core_sync_tool.add_telemetry_attributes(
                    telemetry_attributes
                )
            tools.append(ToolboxTool(core_tool=core_sync_tool))
        return tools

    def close(self):
        """Close the underlying synchronous client."""
        self.__core_client.close()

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
        self.close()

    def __enter__(self):
        """
        Enter the runtime context related to this client instance.

        Allows the client to be used as a context manager
        (e.g., `with ToolboxClient(...) as client:`).

        Returns:
            self: The client instance itself.
        """
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """
        Exit the runtime context and close the internally managed session.

        Allows the client to be used as a context manager
        (e.g., `with ToolboxClient(...) as client:`).
        """
        self.close()
