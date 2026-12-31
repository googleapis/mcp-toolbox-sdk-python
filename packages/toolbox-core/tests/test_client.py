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
from typing import Mapping, Optional
from unittest.mock import AsyncMock, Mock, patch

import pytest
from aiohttp import web
from aiohttp.test_utils import TestServer

from tests.constants import TOOLBOX_SERVER_URL_STABLE
from toolbox_core.client import ToolboxClient, _McpTransportProxy
from toolbox_core.exceptions import ProtocolNegotiationError
from toolbox_core.itransport import ITransport
from toolbox_core.mcp_transport import McpHttpTransportV20260728
from toolbox_core.protocol import (
    ManifestSchema,
    ParameterSchema,
    Protocol,
    TelemetryAttributes,
    ToolSchema,
)

TEST_BASE_URL = "http://toolbox.example.com"


class MockTransport(ITransport):
    """A mock transport for testing the ToolboxClient."""

    def __init__(self, base_url: str):
        self._base_url = base_url
        self.tool_get_mock = AsyncMock()
        self.tools_list_mock = AsyncMock()
        self.tool_invoke_mock = AsyncMock()
        self.close_mock = AsyncMock()

    @property
    def base_url(self) -> str:
        return self._base_url

    async def tool_get(
        self, tool_name: str, headers: Optional[Mapping[str, str]] = None
    ) -> ManifestSchema:
        return await self.tool_get_mock(tool_name, headers)

    async def tools_list(
        self,
        toolset_name: Optional[str] = None,
        headers: Optional[Mapping[str, str]] = None,
    ) -> ManifestSchema:
        return await self.tools_list_mock(toolset_name, headers)

    async def tool_invoke(
        self,
        tool_name: str,
        arguments: dict,
        headers: Mapping[str, str],
        telemetry_attributes: Optional[TelemetryAttributes] = None,
        secure_arguments: Optional[dict] = None,
    ) -> str:
        return await self.tool_invoke_mock(tool_name, arguments, headers)

    async def close(self):
        await self.close_mock()


@pytest.fixture
def mock_transport() -> MockTransport:
    """Provides a mock transport instance."""
    return MockTransport(TEST_BASE_URL)


@pytest.fixture()
def test_tool_str():
    return ToolSchema(
        description="Test Tool with String input",
        parameters=[
            ParameterSchema(
                name="param1", type="string", description="Description of Param1"
            )
        ],
    )


@pytest.fixture()
def test_tool_int_bool():
    return ToolSchema(
        description="Test Tool with Int, Bool",
        parameters=[
            ParameterSchema(name="argA", type="integer", description="Argument A"),
            ParameterSchema(name="argB", type="boolean", description="Argument B"),
        ],
    )


@pytest.fixture()
def test_tool_auth():
    return ToolSchema(
        description="Test Tool with Int,Bool+Auth",
        parameters=[
            ParameterSchema(name="argA", type="integer", description="Argument A"),
            ParameterSchema(
                name="argB",
                type="boolean",
                description="Argument B",
                authSources=["my-auth-service"],
            ),
        ],
    )


@pytest.fixture
def tool_schema_minimal():
    """A tool with no parameters, no auth."""
    return ToolSchema(
        description="Minimal Test Tool",
        parameters=[],
    )


@pytest.fixture
def tool_schema_requires_auth_X():
    """A tool requiring 'auth_service_X'."""
    return ToolSchema(
        description="Tool Requiring Auth X",
        parameters=[
            ParameterSchema(
                name="auth_param_X",
                type="string",
                description="Auth X Token",
                authSources=["auth_service_X"],
            ),
            ParameterSchema(name="data", type="string", description="Some data"),
        ],
    )


@pytest.fixture
def tool_schema_with_param_P():
    """A tool with a specific parameter 'param_P'."""
    return ToolSchema(
        description="Tool with Parameter P",
        parameters=[
            ParameterSchema(name="param_P", type="string", description="Parameter P"),
        ],
    )


@pytest.mark.asyncio
async def test_load_tool_success(mock_transport, test_tool_str):
    """
    Tests successfully loading a tool when the transport returns a valid manifest.
    """
    TOOL_NAME = "test_tool_1"
    manifest = ManifestSchema(serverVersion="0.0.0", tools={TOOL_NAME: test_tool_str})
    mock_transport.tool_get_mock.return_value = manifest
    mock_transport.tool_invoke_mock.return_value = "ok"

    async with ToolboxClient(TEST_BASE_URL) as client:
        client._ToolboxClient__transport = mock_transport
        loaded_tool = await client.load_tool(TOOL_NAME)

        assert callable(loaded_tool)
        assert loaded_tool.__name__ == TOOL_NAME
        expected_description = (
            test_tool_str.description
            + "\n\nArgs:\n    param1 (str): Description of Param1"
        )
        assert loaded_tool.__doc__ == expected_description

        sig = inspect.signature(loaded_tool)
        assert list(sig.parameters.keys()) == [p.name for p in test_tool_str.parameters]

        assert await loaded_tool("some value") == "ok"
        mock_transport.tool_get_mock.assert_awaited_once_with(TOOL_NAME, {})
        mock_transport.tool_invoke_mock.assert_awaited_once_with(
            TOOL_NAME, {"param1": "some value"}, {}
        )


@pytest.mark.asyncio
async def test_load_toolset_success(mock_transport, test_tool_str, test_tool_int_bool):
    """Tests successfully loading a toolset with multiple tools."""
    TOOLSET_NAME = "my_toolset"
    TOOL1 = "tool1"
    TOOL2 = "tool2"
    manifest = ManifestSchema(
        serverVersion="0.0.0", tools={TOOL1: test_tool_str, TOOL2: test_tool_int_bool}
    )
    mock_transport.tools_list_mock.return_value = manifest

    async with ToolboxClient(TEST_BASE_URL) as client:
        client._ToolboxClient__transport = mock_transport
        tools = await client.load_toolset(TOOLSET_NAME)

        assert isinstance(tools, list)
        assert len(tools) == len(manifest.tools)
        assert {t.__name__ for t in tools} == manifest.tools.keys()
        mock_transport.tools_list_mock.assert_awaited_once_with(TOOLSET_NAME, {})


@pytest.mark.asyncio
async def test_invoke_tool_server_error(mock_transport, test_tool_str):
    """Tests that invoking a tool raises an Exception when the transport raises an error."""
    TOOL_NAME = "server_error_tool"
    ERROR_MESSAGE = "Simulated Server Error"
    manifest = ManifestSchema(serverVersion="0.0.0", tools={TOOL_NAME: test_tool_str})
    mock_transport.tool_get_mock.return_value = manifest
    mock_transport.tool_invoke_mock.side_effect = Exception(ERROR_MESSAGE)

    async with ToolboxClient(TEST_BASE_URL) as client:
        client._ToolboxClient__transport = mock_transport
        loaded_tool = await client.load_tool(TOOL_NAME)

        with pytest.raises(Exception, match=ERROR_MESSAGE):
            await loaded_tool(param1="some input")


@pytest.mark.asyncio
async def test_load_tool_not_found_in_manifest(mock_transport, test_tool_str):
    """
    Tests that load_tool raises an Exception when the requested tool name is not
    found in the manifest returned by the server.
    """
    ACTUAL_TOOL_IN_MANIFEST = "actual_tool_abc"
    REQUESTED_TOOL_NAME = "non_existent_tool_xyz"
    mismatched_manifest = ManifestSchema(
        serverVersion="0.0.0", tools={ACTUAL_TOOL_IN_MANIFEST: test_tool_str}
    )
    mock_transport.tool_get_mock.return_value = mismatched_manifest

    async with ToolboxClient(TEST_BASE_URL) as client:
        client._ToolboxClient__transport = mock_transport
        with pytest.raises(
            ValueError, match=f"Tool '{REQUESTED_TOOL_NAME}' not found!"
        ):
            await client.load_tool(REQUESTED_TOOL_NAME)

    mock_transport.tool_get_mock.assert_awaited_once_with(REQUESTED_TOOL_NAME, {})


@pytest.mark.asyncio
async def test_load_tool_protocol_fallback_success(test_tool_str):
    """
    Tests that the client successfully swaps transports and retries when a
    ProtocolNegotiationError is raised.
    """
    TOOL_NAME = "test_tool_1"
    manifest = ManifestSchema(serverVersion="0.0.0", tools={TOOL_NAME: test_tool_str})

    from toolbox_core.exceptions import ProtocolNegotiationError

    # We need to mock the transports that client.py will instantiate
    with (
        patch("toolbox_core.client.McpHttpTransportV20260728") as mock_2026_cls,
        patch("toolbox_core.client.McpHttpTransportV20250618") as mock_2025_cls,
    ):

        mock_2026 = AsyncMock()
        mock_2026.base_url = TEST_BASE_URL
        mock_2026.tool_get.side_effect = ProtocolNegotiationError("2025-06-18")
        mock_2026_cls.return_value = mock_2026

        mock_2025 = AsyncMock()
        mock_2025.base_url = TEST_BASE_URL
        mock_2025.tool_get.return_value = manifest
        mock_2025.tool_invoke.return_value = "ok_from_fallback"
        mock_2025_cls.return_value = mock_2025

        async with ToolboxClient(TEST_BASE_URL, protocol=Protocol.MCP_DRAFT) as client:
            # This should trigger the fallback
            loaded_tool = await client.load_tool(TOOL_NAME)

            # Assert the first transport was closed
            mock_2026.close.assert_awaited_once()

            # Assert the second transport was instantiated and used
            mock_2025_cls.assert_called_once()
            mock_2025.tool_get.assert_awaited_once_with(TOOL_NAME, {})

            # Assert the tool was bound to the *new* transport
            assert await loaded_tool("some value") == "ok_from_fallback"
            mock_2025.tool_invoke.assert_awaited_once_with(
                TOOL_NAME, {"param1": "some value"}, {}
            )


@pytest.mark.asyncio
async def test_load_tool_protocol_fallback_infinite_loop_prevention(test_tool_str):
    """
    Tests that if the fallback transport *also* raises ProtocolNegotiationError,
    the client does not get stuck in an infinite loop.
    """
    TOOL_NAME = "test_tool_1"

    from toolbox_core.exceptions import ProtocolNegotiationError

    with (
        patch("toolbox_core.client.McpHttpTransportV20260728") as mock_2026_cls,
        patch("toolbox_core.client.McpHttpTransportV20250618") as mock_2025_cls,
        patch("toolbox_core.client.McpHttpTransportV20241105") as mock_2024_cls,
    ):

        mock_2026 = AsyncMock()
        mock_2026.base_url = TEST_BASE_URL
        mock_2026.tool_get.side_effect = ProtocolNegotiationError("2025-06-18")
        mock_2026_cls.return_value = mock_2026

        mock_2025 = AsyncMock()
        mock_2025.base_url = TEST_BASE_URL
        # The fallback transport also throws the error trying to fall back to 2024-11-05
        mock_2025.tool_get.side_effect = ProtocolNegotiationError("2024-11-05")
        mock_2025_cls.return_value = mock_2025

        mock_2024 = AsyncMock()
        mock_2024.base_url = TEST_BASE_URL
        # The 2024-11-05 transport also throws ProtocolNegotiationError("2024-11-05")
        mock_2024.tool_get.side_effect = ProtocolNegotiationError("2024-11-05")
        mock_2024_cls.return_value = mock_2024

        async with ToolboxClient(TEST_BASE_URL, protocol=Protocol.MCP_DRAFT) as client:
            with pytest.raises(
                ProtocolNegotiationError,
                match="Server requires protocol fallback to 2024-11-05",
            ):
                await client.load_tool(TOOL_NAME)

            # Assert we tried all steps, but then let the exception bubble up instead of looping infinitely
            mock_2026.tool_get.assert_awaited_once()
            mock_2025.tool_get.assert_awaited_once()
            mock_2024.tool_get.assert_awaited_once()


class TestAuth:
    @pytest.fixture
    def expected_header(self):
        return "some_token_for_testing"

    @pytest.fixture
    def tool_name(self):
        return "tool1"

    @pytest.fixture
    def mock_transport_auth(self, test_tool_auth, tool_name, expected_header):
        transport = MockTransport(TEST_BASE_URL)
        manifest = ManifestSchema(
            serverVersion="0.0.0", tools={tool_name: test_tool_auth}
        )
        transport.tool_get_mock.return_value = manifest

        async def invoke_checker(t_name, args, headers):
            assert headers.get("my-auth-service_token") == expected_header
            return "{}"

        transport.tool_invoke_mock.side_effect = invoke_checker
        return transport

    @pytest.mark.asyncio
    async def test_auth_with_load_tool_success(
        self, tool_name, expected_header, mock_transport_auth
    ):
        """Tests 'load_tool' with auth token is specified."""

        def token_handler():
            return expected_header

        async with ToolboxClient(TEST_BASE_URL) as client:
            client._ToolboxClient__transport = mock_transport_auth
            tool = await client.load_tool(
                tool_name, auth_token_getters={"my-auth-service": token_handler}
            )
            await tool(5)
            mock_transport_auth.tool_invoke_mock.assert_awaited_once()

    @pytest.mark.asyncio
    async def test_auth_with_add_token_success(
        self, tool_name, expected_header, mock_transport_auth
    ):
        """Tests 'add_auth_token_getters' with auth token is specified."""

        def token_handler():
            return expected_header

        async with ToolboxClient(TEST_BASE_URL) as client:
            client._ToolboxClient__transport = mock_transport_auth
            tool = await client.load_tool(tool_name)
            tool = tool.add_auth_token_getters({"my-auth-service": token_handler})
            await tool(5)
            mock_transport_auth.tool_invoke_mock.assert_awaited_once()

    @pytest.mark.asyncio
    async def test_auth_with_load_tool_fail_no_token(
        self, tool_name, mock_transport_auth
    ):
        """Tests 'load_tool' without required auth token fails."""
        async with ToolboxClient(TEST_BASE_URL) as client:
            client._ToolboxClient__transport = mock_transport_auth
            tool = await client.load_tool(tool_name)
            with pytest.raises(Exception):
                await tool(5)
            mock_transport_auth.tool_invoke_mock.assert_not_called()

    @pytest.mark.asyncio
    async def test_add_auth_token_getters_duplicate_fail(
        self, tool_name, mock_transport_auth
    ):
        """
        Tests that adding a duplicate auth token getter raises ValueError.
        """
        AUTH_SERVICE = "my-auth-service"
        async with ToolboxClient(TEST_BASE_URL) as client:
            client._ToolboxClient__transport = mock_transport_auth
            tool = await client.load_tool(tool_name)
            authed_tool = tool.add_auth_token_getters({AUTH_SERVICE: lambda: "token1"})
            with pytest.raises(
                ValueError,
                match=f"Authentication source\\(s\\) `{AUTH_SERVICE}` already registered in tool `{tool_name}`.",
            ):
                authed_tool.add_auth_token_getters({AUTH_SERVICE: lambda: "token2"})

    @pytest.mark.asyncio
    async def test_add_auth_token_getters_missing_fail(
        self, tool_name, mock_transport_auth
    ):
        """
        Tests that adding a missing auth token getter raises ValueError.
        """
        AUTH_SERVICE = "xmy-auth-service"
        async with ToolboxClient(TEST_BASE_URL) as client:
            client._ToolboxClient__transport = mock_transport_auth
            tool = await client.load_tool(tool_name)
            with pytest.raises(
                ValueError,
                match=f"Authentication source\\(s\\) `{AUTH_SERVICE}` unused by tool `{tool_name}`.",
            ):
                tool.add_auth_token_getters({AUTH_SERVICE: lambda: "token"})

    @pytest.mark.asyncio
    async def test_constructor_getters_missing_fail(
        self, tool_name, mock_transport_auth
    ):
        """
        Tests that providing a missing auth token getter in constructor raises ValueError.
        """
        AUTH_SERVICE = "xmy-auth-service"
        async with ToolboxClient(TEST_BASE_URL) as client:
            client._ToolboxClient__transport = mock_transport_auth
            with pytest.raises(
                ValueError,
                match=f"Validation failed for tool '{tool_name}': unused auth tokens: {AUTH_SERVICE}.",
            ):
                await client.load_tool(
                    tool_name, auth_token_getters={AUTH_SERVICE: lambda: "token"}
                )


class TestValidation:
    """Tests related to the bound_params and auth token validation functionality."""

    @pytest.mark.asyncio
    async def test_load_tool_with_bound_param_success(
        self, mock_transport, tool_schema_with_param_P
    ):
        """Tests loading a tool with a successfully bound parameter."""
        TOOL_NAME = "tool_with_p"
        BOUND_VALUE = "this_is_bound"
        manifest = ManifestSchema(
            serverVersion="0.0.0", tools={TOOL_NAME: tool_schema_with_param_P}
        )
        mock_transport.tool_get_mock.return_value = manifest

        async with ToolboxClient(TEST_BASE_URL) as client:
            client._ToolboxClient__transport = mock_transport
            tool = await client.load_tool(
                TOOL_NAME, bound_params={"param_P": BOUND_VALUE}
            )

            # The bound parameter should no longer be in the signature
            assert "param_P" not in inspect.signature(tool).parameters
            # Invoking the tool should not require the bound parameter
            await tool()
            mock_transport.tool_invoke_mock.assert_awaited_once_with(
                TOOL_NAME, {"param_P": BOUND_VALUE}, {}
            )

    @pytest.mark.asyncio
    async def test_load_tool_with_unused_bound_param_fail(
        self, mock_transport, tool_schema_minimal
    ):
        """Tests that load_tool fails if a bound_param is unused."""
        TOOL_NAME = "minimal_tool"
        manifest = ManifestSchema(
            serverVersion="0.0.0", tools={TOOL_NAME: tool_schema_minimal}
        )
        mock_transport.tool_get_mock.return_value = manifest

        async with ToolboxClient(TEST_BASE_URL) as client:
            client._ToolboxClient__transport = mock_transport
            with pytest.raises(
                ValueError,
                match=f"Validation failed for tool '{TOOL_NAME}': unused bound parameters: unused_param.",
            ):
                await client.load_tool(
                    TOOL_NAME, bound_params={"unused_param": "some_value"}
                )

    @pytest.mark.asyncio
    async def test_load_toolset_strict_with_fully_used_bound_param_success(
        self, mock_transport, tool_schema_with_param_P
    ):
        """Tests that load_toolset succeeds in strict mode when every tool uses all bound params."""
        TOOL_P1 = "tool_with_p1"
        TOOL_P2 = "tool_with_p2"
        manifest = ManifestSchema(
            serverVersion="0.0.0",
            tools={
                TOOL_P1: tool_schema_with_param_P,
                TOOL_P2: tool_schema_with_param_P,
            },
        )
        mock_transport.tools_list_mock.return_value = manifest

        async with ToolboxClient(TEST_BASE_URL) as client:
            client._ToolboxClient__transport = mock_transport
            tools = await client.load_toolset(
                bound_params={"param_P": "some_value"}, strict=True
            )

        assert len(tools) == 2
        assert {t.__name__ for t in tools} == {TOOL_P1, TOOL_P2}
        assert all("param_P" not in t.__signature__.parameters for t in tools)

    @pytest.mark.asyncio
    async def test_load_toolset_strict_with_partially_used_bound_param_fail(
        self, mock_transport, tool_schema_with_param_P, tool_schema_minimal
    ):
        """Tests that load_toolset fails in strict mode if a bound_param is only used by some tools."""
        TOOL_P = "tool_with_p"
        TOOL_MIN = "minimal_tool"
        manifest = ManifestSchema(
            serverVersion="0.0.0",
            tools={TOOL_P: tool_schema_with_param_P, TOOL_MIN: tool_schema_minimal},
        )
        mock_transport.tools_list_mock.return_value = manifest

        async with ToolboxClient(TEST_BASE_URL) as client:
            client._ToolboxClient__transport = mock_transport
            with pytest.raises(
                ValueError,
                match=f"Validation failed for tool '{TOOL_MIN}': unused bound parameters: param_P.",
            ):
                await client.load_toolset(
                    bound_params={"param_P": "some_value"}, strict=True
                )

    @pytest.mark.asyncio
    async def test_load_toolset_non_strict_with_unused_bound_param_fail(
        self, mock_transport, tool_schema_minimal
    ):
        """Tests that load_toolset fails in non-strict mode if a bound_param is used by no tools."""
        manifest = ManifestSchema(
            serverVersion="0.0.0", tools={"tool1": tool_schema_minimal}
        )
        mock_transport.tools_list_mock.return_value = manifest
        TOOLSET_NAME = "my_set"

        async with ToolboxClient(TEST_BASE_URL) as client:
            client._ToolboxClient__transport = mock_transport
            with pytest.raises(
                ValueError,
                match=f"Validation failed for toolset '{TOOLSET_NAME}': unused bound parameters could not be applied to any tool: param_Z.",
            ):
                await client.load_toolset(
                    TOOLSET_NAME, bound_params={"param_Z": "some_value"}
                )

    @pytest.mark.asyncio
    async def test_load_toolset_strict_with_fully_used_auth_success(
        self, mock_transport, tool_schema_requires_auth_X
    ):
        """Tests that load_toolset succeeds in strict mode when every tool uses all auth tokens."""
        TOOL_AUTH1 = "tool_with_auth1"
        TOOL_AUTH2 = "tool_with_auth2"
        manifest = ManifestSchema(
            serverVersion="0.0.0",
            tools={
                TOOL_AUTH1: tool_schema_requires_auth_X,
                TOOL_AUTH2: tool_schema_requires_auth_X,
            },
        )
        mock_transport.tools_list_mock.return_value = manifest

        async with ToolboxClient(TEST_BASE_URL) as client:
            client._ToolboxClient__transport = mock_transport
            tools = await client.load_toolset(
                auth_token_getters={"auth_service_X": lambda: "token"}, strict=True
            )

        assert len(tools) == 2
        assert {t.__name__ for t in tools} == {TOOL_AUTH1, TOOL_AUTH2}
        assert all(t._required_authn_params == {} for t in tools)
        assert all(t._required_authz_tokens == () for t in tools)

    @pytest.mark.asyncio
    async def test_load_toolset_strict_with_partially_used_auth_fail(
        self, mock_transport, tool_schema_requires_auth_X, tool_schema_minimal
    ):
        """Tests that load_toolset fails in strict mode if an auth token is only used by some tools."""
        TOOL_AUTH = "tool_with_auth"
        TOOL_MIN = "minimal_tool"
        manifest = ManifestSchema(
            serverVersion="0.0.0",
            tools={
                TOOL_AUTH: tool_schema_requires_auth_X,
                TOOL_MIN: tool_schema_minimal,
            },
        )
        mock_transport.tools_list_mock.return_value = manifest

        async with ToolboxClient(TEST_BASE_URL) as client:
            client._ToolboxClient__transport = mock_transport
            with pytest.raises(
                ValueError,
                match=f"Validation failed for tool '{TOOL_MIN}': unused auth tokens: auth_service_X.",
            ):
                await client.load_toolset(
                    auth_token_getters={"auth_service_X": lambda: "token"}, strict=True
                )

    @pytest.mark.asyncio
    async def test_load_toolset_non_strict_with_unused_auth_fail(
        self, mock_transport, tool_schema_minimal
    ):
        """Tests that load_toolset fails in non-strict mode if an auth token is used by no tools."""
        manifest = ManifestSchema(
            serverVersion="0.0.0", tools={"tool1": tool_schema_minimal}
        )
        mock_transport.tools_list_mock.return_value = manifest
        TOOLSET_NAME = "my_set"

        async with ToolboxClient(TEST_BASE_URL) as client:
            client._ToolboxClient__transport = mock_transport
            with pytest.raises(
                ValueError,
                match=f"Validation failed for toolset '{TOOLSET_NAME}': unused auth tokens could not be applied to any tool: auth_service_Z.",
            ):
                await client.load_toolset(
                    TOOLSET_NAME,
                    auth_token_getters={"auth_service_Z": lambda: "token"},
                )


@pytest.fixture
def static_header() -> dict[str, str]:
    return {"X-Static-Header": "static-value"}


@pytest.fixture
def sync_callable_header_value() -> str:
    return "sync-callable-value"


@pytest.fixture
def sync_callable_header(sync_callable_header_value) -> dict[str, Mock]:
    return {"X-Sync-Callable-Header": Mock(return_value=sync_callable_header_value)}


@pytest.fixture
def async_callable_header_value() -> str:
    return "async-callable-value"


@pytest.fixture
def async_callable_header(async_callable_header_value) -> dict[str, AsyncMock]:
    return {
        "X-Async-Callable-Header": AsyncMock(return_value=async_callable_header_value)
    }


class TestClientHeaders:
    """Tests related to client headers."""

    def create_callback_factory(self, expected_header, callback_payload):
        async def callback(request, *args, **kwargs):
            for key, value in expected_header.items():
                assert request.headers[key] == value
            return web.json_response(callback_payload)

        return callback

    @pytest.mark.asyncio
    async def test_add_headers_success(self, mock_transport, tool_schema_minimal):
        """Tests that headers added via the deprecated add_headers are sent."""
        TOOL_NAME = "some_tool"
        manifest = ManifestSchema(
            serverVersion="0.0.0", tools={TOOL_NAME: tool_schema_minimal}
        )
        mock_transport.tool_get_mock.return_value = manifest

        with pytest.warns(DeprecationWarning):
            client = ToolboxClient(TEST_BASE_URL)
            client._ToolboxClient__transport = mock_transport
            client.add_headers({"X-Test-Header": "TestValue"})

        await client.load_tool(TOOL_NAME)
        mock_transport.tool_get_mock.assert_awaited_once_with(
            TOOL_NAME, {"X-Test-Header": "TestValue"}
        )
        await client.close()

    @pytest.mark.asyncio
    async def test_load_tool_with_sync_callable_headers(
        self,
        mock_transport,
        test_tool_str,
        sync_callable_header,
        sync_callable_header_value,
    ):
        """Tests loading and invoking a tool with sync callable client
        headers."""
        tool_name = "tool_with_sync_callable_headers"
        manifest = ManifestSchema(
            serverVersion="0.0.0", tools={tool_name: test_tool_str}
        )
        expected_payload = {"result": "ok_sync"}
        header_key = list(sync_callable_header.keys())[0]
        header_mock = sync_callable_header[header_key]
        resolved_header = {header_key: sync_callable_header_value}

        mock_transport.tool_get_mock.return_value = manifest
        mock_transport.tool_invoke_mock.return_value = expected_payload["result"]

        async with ToolboxClient(
            TEST_BASE_URL, client_headers=sync_callable_header
        ) as client:
            client._ToolboxClient__transport = mock_transport
            tool = await client.load_tool(tool_name)
            header_mock.assert_called_once()  # GET

            header_mock.reset_mock()  # Reset before invoke

            result = await tool(param1="test")
            assert result == expected_payload["result"]
            header_mock.assert_called_once()  # POST/invoke
            mock_transport.tool_get_mock.assert_awaited_once_with(
                tool_name, resolved_header
            )
            mock_transport.tool_invoke_mock.assert_awaited_once_with(
                tool_name, {"param1": "test"}, resolved_header
            )

    @pytest.mark.asyncio
    async def test_load_tool_with_async_callable_headers(
        self,
        mock_transport,
        test_tool_str,
        async_callable_header,
        async_callable_header_value,
    ):
        """Tests loading and invoking a tool with async callable client
        headers."""
        tool_name = "tool_with_async_callable_headers"
        manifest = ManifestSchema(
            serverVersion="0.0.0", tools={tool_name: test_tool_str}
        )
        expected_payload = {"result": "ok_async"}

        header_key = list(async_callable_header.keys())[0]
        header_mock: AsyncMock = async_callable_header[header_key]  # Get the AsyncMock

        # Calculate expected result using the VALUE fixture
        resolved_header = {header_key: async_callable_header_value}

        mock_transport.tool_get_mock.return_value = manifest
        mock_transport.tool_invoke_mock.return_value = expected_payload["result"]

        async with ToolboxClient(
            TEST_BASE_URL, client_headers=async_callable_header
        ) as client:
            client._ToolboxClient__transport = mock_transport
            tool = await client.load_tool(tool_name)
            header_mock.assert_awaited_once()  # GET

            header_mock.reset_mock()

            result = await tool(param1="test")
            assert result == expected_payload["result"]
            header_mock.assert_awaited_once()  # POST/invoke
            mock_transport.tool_get_mock.assert_awaited_once_with(
                tool_name, resolved_header
            )
            mock_transport.tool_invoke_mock.assert_awaited_once_with(
                tool_name, {"param1": "test"}, resolved_header
            )

    @pytest.mark.asyncio
    async def test_load_toolset_with_headers(
        self, mock_transport, test_tool_str, static_header
    ):
        """Tests loading a toolset with client headers."""
        toolset_name = "toolset_with_headers"
        tool_name = "tool_in_set"
        manifest = ManifestSchema(
            serverVersion="0.0.0", tools={tool_name: test_tool_str}
        )
        mock_transport.tools_list_mock.return_value = manifest

        async with ToolboxClient(TEST_BASE_URL, client_headers=static_header) as client:
            client._ToolboxClient__transport = mock_transport
            tools = await client.load_toolset(toolset_name)
            assert len(tools) == 1
            assert tools[0].__name__ == tool_name
            mock_transport.tools_list_mock.assert_awaited_once_with(
                toolset_name, static_header
            )

    @pytest.mark.asyncio
    async def test_add_headers_deprecation_warning(self):
        """Tests that add_headers issues a DeprecationWarning."""
        async with ToolboxClient(TEST_BASE_URL) as client:
            with pytest.warns(
                DeprecationWarning,
                match="Use the `client_headers` parameter in the ToolboxClient constructor instead.",
            ):
                client.add_headers({"X-Deprecated-Test": "value"})

    @pytest.mark.asyncio
    async def test_add_headers_duplicate_fail(self, static_header):
        """Tests that adding a duplicate header via add_headers raises
        ValueError."""
        async with ToolboxClient(TEST_BASE_URL, client_headers=static_header) as client:
            with pytest.warns(
                DeprecationWarning,
                match="Use the `client_headers` parameter in the ToolboxClient constructor instead.",
            ):
                with pytest.raises(
                    ValueError,
                    match=f"Client header\\(s\\) `X-Static-Header` already registered",
                ):
                    client.add_headers(static_header)


@pytest.mark.asyncio
async def test_client_init_with_client_info():
    """Tests that client_name and client_version are passed to the transport."""
    client_name = "test-client"
    client_version = "1.2.3"

    with patch("toolbox_core.client.McpHttpTransportV20251125") as mock_transport:
        ToolboxClient(
            TEST_BASE_URL,
            protocol=Protocol.MCP_v20251125,
            client_name=client_name,
            client_version=client_version,
        )
        mock_transport.assert_called_once()
        call_args = mock_transport.call_args[0]
        assert call_args[3] == client_name
        assert call_args[4] == client_version


def test_toolbox_client_no_warning_on_mcp():
    """Test that initializing ToolboxClient with Protocol.MCP issues NO DeprecationWarning."""
    # Mock the transport to avoid actual connection attempts or MCP version warnings
    with patch("toolbox_core.client.McpHttpTransportV20260728") as mock_transport:
        with warnings.catch_warnings(record=True) as w:
            warnings.simplefilter("always")

            client = ToolboxClient(TOOLBOX_SERVER_URL_STABLE, protocol=Protocol.MCP)
            assert len(w) == 0


def test_toolbox_client_no_warning_on_explicit_mcp_version():
    """Test that specific MCP versions do not trigger the toolbox deprecation warning."""
    with patch("toolbox_core.client.McpHttpTransportV20251125") as mock_transport:
        with warnings.catch_warnings(record=True) as w:
            warnings.simplefilter("always")

            client = ToolboxClient(
                TOOLBOX_SERVER_URL_STABLE, protocol=Protocol.MCP_v20251125
            )
            assert len(w) == 0


def test_toolbox_client_custom_protocols():
    """Test that custom protocols array is correctly parsed and sorted."""
    with patch("toolbox_core.client._McpTransportProxy") as mock_proxy:
        client = ToolboxClient(
            TOOLBOX_SERVER_URL_STABLE,
            protocol=[Protocol.MCP_v20241105, Protocol.MCP_DRAFT, "2025-06-18"],
        )
        mock_proxy.assert_called_once()
        args, kwargs = mock_proxy.call_args

        # Check initial_protocol
        assert args[2] == Protocol.MCP_DRAFT
        # Check supported_protocols (must be sorted from newest to oldest)
        assert args[6] == ["2026-07-28", "2025-06-18", "2024-11-05"]


def test_toolbox_client_custom_protocols_invalid():
    """Test that custom protocols array raises error when no valid protocols are found."""

    with pytest.raises(ValueError, match="protocol list cannot be empty"):
        ToolboxClient(TOOLBOX_SERVER_URL_STABLE, protocol=[])

    with pytest.raises(ValueError, match="No supported protocol version found"):
        ToolboxClient(TOOLBOX_SERVER_URL_STABLE, protocol=["invalid-version"])


def test_toolbox_client_custom_protocols_unrecognized_warning(caplog):
    """Test that custom protocols list with unrecognized versions logs a warning and proceeds with valid ones."""
    with patch("toolbox_core.client._McpTransportProxy") as mock_proxy:
        with caplog.at_level("WARNING"):
            client = ToolboxClient(
                TOOLBOX_SERVER_URL_STABLE,
                protocol=["UNSUPPORTED-FUTURE-PROTOCOL-v99", Protocol.MCP_v20251125],
            )
            mock_proxy.assert_called_once()
            args, _ = mock_proxy.call_args

            # Verify warning was logged
            assert (
                "Ignoring unrecognized protocol version(s) in request list: ['UNSUPPORTED-FUTURE-PROTOCOL-v99']"
                in caplog.text
            )

            # Verify initial_protocol was resolved to the valid protocol
            assert args[2] == Protocol.MCP_v20251125
            assert args[6] == ["2025-11-25"]


@pytest.mark.asyncio
async def test_artificial_array():
    """The Artificial Array Test: simulate server returning 2025-03-26, should fallback to 2024-11-05."""
    proxy = _McpTransportProxy(
        "http://mock",
        None,
        Protocol.MCP_DRAFT,
        None,
        None,
        False,
        [Protocol.MCP_DRAFT.value, Protocol.MCP_v20241105.value],
    )

    proxy._active_transport.tool_get = AsyncMock(
        side_effect=ProtocolNegotiationError(Protocol.MCP_v20250326.value)
    )

    with patch.object(proxy, "_create_transport") as mock_create:
        mock_new_transport = AsyncMock()
        mock_new_transport.tool_get.return_value = "success"
        mock_create.return_value = mock_new_transport

        res = await proxy.tool_get("mock")

        assert res == "success"
        mock_create.assert_called_with(Protocol.MCP_v20241105)


@pytest.mark.asyncio
async def test_cascading_fallback():
    """The Cascading Fallback Test: simulate server stateless generic error which throws the next stateful version."""
    proxy = _McpTransportProxy(
        "http://mock",
        None,
        Protocol.MCP_DRAFT,
        None,
        None,
        False,
        [Protocol.MCP_DRAFT.value, Protocol.MCP_v20251125.value],
    )

    proxy._active_transport.tool_get = AsyncMock(
        side_effect=ProtocolNegotiationError(Protocol.MCP_v20251125.value)
    )

    with patch.object(proxy, "_create_transport") as mock_create:
        mock_new_transport = AsyncMock()
        mock_new_transport.tool_get.return_value = "success"
        mock_create.return_value = mock_new_transport

        res = await proxy.tool_get("mock")

        assert res == "success"
        mock_create.assert_called_with(Protocol.MCP_v20251125)


@pytest.mark.asyncio
async def test_strict_constraint():
    """The Strict Constraint Test: simulate legacy server returning an unsupported old version."""
    proxy = _McpTransportProxy(
        "http://mock",
        None,
        Protocol.MCP_DRAFT,
        None,
        None,
        False,
        [Protocol.MCP_DRAFT.value, Protocol.MCP_v20251125.value],
    )

    proxy._active_transport.tool_get = AsyncMock(
        side_effect=ProtocolNegotiationError(Protocol.MCP_v20241105.value)
    )

    with pytest.raises(RuntimeError, match="No mutually supported protocol version"):
        await proxy.tool_get("mock")


@pytest.mark.asyncio
async def test_modern_smart_fallback():
    """The Modern Smart-Fallback Test: simulate modern payload correctly returning pre-intersected fallback."""
    proxy = _McpTransportProxy(
        "http://mock",
        None,
        Protocol.MCP_DRAFT,
        None,
        None,
        False,
        [Protocol.MCP_DRAFT.value, Protocol.MCP_v20241105.value],
    )

    proxy._active_transport.tool_get = AsyncMock(
        side_effect=ProtocolNegotiationError(Protocol.MCP_v20241105.value)
    )

    with patch.object(proxy, "_create_transport") as mock_create:
        mock_new_transport = AsyncMock()
        mock_new_transport.tool_get.return_value = "success"
        mock_create.return_value = mock_new_transport

        res = await proxy.tool_get("mock")

        assert res == "success"
        mock_create.assert_called_with(Protocol.MCP_v20241105)


@pytest.mark.asyncio
async def test_multistep_cascading_fallback():
    """Multi-step Cascading Fallback Test across three transport versions (Draft -> 20251125 -> 20241105)."""
    proxy = _McpTransportProxy(
        "http://mock",
        None,
        Protocol.MCP_DRAFT,
        None,
        None,
        False,
        [
            Protocol.MCP_DRAFT.value,
            Protocol.MCP_v20251125.value,
            Protocol.MCP_v20241105.value,
        ],
    )

    t1 = AsyncMock()
    t1.tool_get.side_effect = ProtocolNegotiationError(Protocol.MCP_v20251125.value)

    t2 = AsyncMock()
    t2.tool_get.side_effect = ProtocolNegotiationError(Protocol.MCP_v20241105.value)

    t3 = AsyncMock()
    t3.tool_get.return_value = "success"

    proxy._active_transport = t1

    with patch.object(proxy, "_create_transport") as mock_create:
        mock_create.side_effect = [t2, t3]

        res = await proxy.tool_get("mock")

        assert res == "success"
        assert mock_create.call_count == 2
        assert mock_create.call_args_list[0][0][0] == Protocol.MCP_v20251125
        assert mock_create.call_args_list[1][0][0] == Protocol.MCP_v20241105


@pytest.mark.asyncio
async def test_concurrent_requests_share_one_fallback():
    """Concurrent first requests must all succeed when the server needs a fallback."""
    rejected = 0
    initialized = 0
    all_rejected = asyncio.Event()
    fallback_started = asyncio.Event()

    async def handler(request):
        nonlocal rejected, initialized
        body = await request.json()
        if request.headers.get("MCP-Protocol-Version") == Protocol.MCP_v20260728:
            rejected += 1
            if rejected == 3:
                all_rejected.set()
            await asyncio.wait_for(all_rejected.wait(), timeout=5)
            if request.path != "/mcp/":
                # Keep this request in flight while the others switch protocol.
                await asyncio.wait_for(fallback_started.wait(), timeout=5)
            return web.json_response({"error": "invalid protocol version"}, status=400)
        if body["method"] == "notifications/initialized":
            return web.Response(status=204)
        if body["method"] == "initialize":
            initialized += 1
            fallback_started.set()
            result = {
                "protocolVersion": body["params"]["protocolVersion"],
                "capabilities": {"tools": {"listChanged": False}},
                "serverInfo": {"name": "toolbox", "version": "1.0.0"},
            }
        else:
            result = {
                "tools": [
                    {"name": name, "description": name, "inputSchema": {}}
                    for name in ("tool_a", "tool_b")
                ]
            }
        return web.json_response({"jsonrpc": "2.0", "id": body["id"], "result": result})

    app = web.Application()
    app.router.add_post("/mcp/", handler)
    app.router.add_post("/mcp/{toolset}", handler)

    with patch.object(
        McpHttpTransportV20260728,
        "close",
        autospec=True,
        side_effect=McpHttpTransportV20260728.close,
    ) as close_replaced:
        async with TestServer(app) as server:
            async with ToolboxClient(
                str(server.make_url("/")), protocol=Protocol.MCP_v20260728
            ) as client:
                tool_a, tool_b, toolset = await asyncio.gather(
                    client.load_tool("tool_a"),
                    client.load_tool("tool_b"),
                    client.load_toolset("my-toolset"),
                )

    assert rejected == 3
    assert initialized == 1
    close_replaced.assert_awaited_once()
    assert (tool_a.__name__, tool_b.__name__) == ("tool_a", "tool_b")
    assert len(toolset) == 2


@pytest.mark.asyncio
async def test_close_during_fallback_closes_all_transports():
    """close() closes a replaced transport that is in use, and stops its retry."""
    release = asyncio.Event()
    rejection = ProtocolNegotiationError(Protocol.MCP_v20251125.value)

    async def reject_when_released(*args):
        await release.wait()
        raise rejection

    replaced = AsyncMock()
    replaced.tool_get.side_effect = rejection
    replaced.tools_list.side_effect = reject_when_released
    active = AsyncMock()
    active.tool_get.return_value = "success"

    with patch.object(
        _McpTransportProxy, "_create_transport", side_effect=[replaced, active]
    ):
        proxy = _McpTransportProxy(
            "http://mock", None, Protocol.MCP_v20260728, None, None, False
        )
        slow_request = asyncio.create_task(proxy.tools_list())
        await asyncio.sleep(0)
        assert await proxy.tool_get("mock") == "success"
        assert list(proxy._in_flight) == [replaced]

        await proxy.close()
        replaced.close.assert_awaited_once()
        active.close.assert_awaited_once()

        release.set()
        with pytest.raises(ProtocolNegotiationError):
            await slow_request

    active.tools_list.assert_not_called()
    replaced.close.assert_awaited_once()
    assert not proxy._in_flight


class TestClientSecureParams:
    """Tests for secure parameters support in ToolboxClient."""

    @pytest.mark.asyncio
    async def test_load_tool_with_secure_params_success(self, mock_transport):
        schema = ToolSchema(
            description="A tool with secure parameters",
            parameters=[
                ParameterSchema(
                    name="query",
                    type="string",
                    description="search query",
                    required=True,
                )
            ],
            secure_parameters=[
                ParameterSchema(
                    name="api_token",
                    type="string",
                    description="API Token",
                    required=True,
                )
            ],
        )
        mock_transport.tool_get_mock.return_value = ManifestSchema(
            serverVersion="1.0.0", tools={"my_tool": schema}
        )

        client = ToolboxClient(TEST_BASE_URL)
        client._ToolboxClient__transport = mock_transport

        tool = await client.load_tool(
            "my_tool",
            secure_params={"api_token": "token-123"},
        )

        assert tool._bound_secure_params == {"api_token": "token-123"}
        assert len(tool._secure_params) == 0

    @pytest.mark.asyncio
    async def test_load_tool_with_unused_secure_params_raises(self, mock_transport):
        schema = ToolSchema(
            description="A tool with secure parameters",
            parameters=[
                ParameterSchema(
                    name="query",
                    type="string",
                    description="search query",
                    required=True,
                )
            ],
            secure_parameters=[
                ParameterSchema(
                    name="api_token",
                    type="string",
                    description="API Token",
                    required=True,
                )
            ],
        )
        mock_transport.tool_get_mock.return_value = ManifestSchema(
            serverVersion="1.0.0", tools={"my_tool": schema}
        )

        client = ToolboxClient(TEST_BASE_URL)
        client._ToolboxClient__transport = mock_transport

        with pytest.raises(
            ValueError,
            match=r"Validation failed for tool 'my_tool': unused secure parameters: extra_token\.",
        ):
            await client.load_tool(
                "my_tool",
                secure_params={"api_token": "token-123", "extra_token": "extra"},
            )

    @pytest.mark.asyncio
    async def test_load_toolset_with_secure_params_success(self, mock_transport):
        schema1 = ToolSchema(
            description="Tool 1",
            parameters=[],
            secure_parameters=[
                ParameterSchema(
                    name="api_token",
                    type="string",
                    description="API Token",
                    required=True,
                )
            ],
        )
        schema2 = ToolSchema(
            description="Tool 2",
            parameters=[],
            secure_parameters=[
                ParameterSchema(
                    name="db_pass",
                    type="string",
                    description="DB Password",
                    required=False,
                )
            ],
        )
        mock_transport.tools_list_mock.return_value = ManifestSchema(
            serverVersion="1.0.0", tools={"tool1": schema1, "tool2": schema2}
        )

        client = ToolboxClient(TEST_BASE_URL)
        client._ToolboxClient__transport = mock_transport

        tools = await client.load_toolset(
            "my_set",
            secure_params={"api_token": "token-123", "db_pass": "pass-123"},
        )

        assert len(tools) == 2
        assert tools[0]._bound_secure_params == {"api_token": "token-123"}
        assert tools[1]._bound_secure_params == {"db_pass": "pass-123"}

    @pytest.mark.asyncio
    async def test_load_toolset_with_unused_secure_params_raises(self, mock_transport):
        schema1 = ToolSchema(
            description="Tool 1",
            parameters=[],
            secure_parameters=[
                ParameterSchema(
                    name="api_token",
                    type="string",
                    description="API Token",
                    required=True,
                )
            ],
        )
        mock_transport.tools_list_mock.return_value = ManifestSchema(
            serverVersion="1.0.0", tools={"tool1": schema1}
        )

        client = ToolboxClient(TEST_BASE_URL)
        client._ToolboxClient__transport = mock_transport

        with pytest.raises(
            ValueError,
            match=r"Validation failed for toolset 'my_set': unused secure parameters could not be applied to any tool: unused_sec\.",
        ):
            await client.load_toolset(
                "my_set",
                secure_params={"api_token": "token-123", "unused_sec": "unused"},
            )
