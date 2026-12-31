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
from typing import Any
from unittest.mock import AsyncMock, Mock

import pytest
import pytest_asyncio
from aiohttp import ClientSession, web
from aiohttp.test_utils import TestServer
from yarl import URL

from toolbox_core.mcp_transport import (
    McpHttpTransportV20241105,
    McpHttpTransportV20250326,
    McpHttpTransportV20250618,
    McpHttpTransportV20251125,
)
from toolbox_core.mcp_transport.transport_base import _McpHttpTransportBase
from toolbox_core.protocol import Protocol, TelemetryAttributes, ToolSchema


class ConcreteTransport(_McpHttpTransportBase):
    """A concrete class for testing the abstract base class."""

    async def _initialize_session(self, headers=None):
        pass

    async def _send_request(self, *args, **kwargs) -> Any:
        pass

    async def tools_list(self, *args, **kwargs):
        pass

    async def tool_get(self, *args, **kwargs):
        pass

    async def tool_invoke(self, *args, **kwargs):
        pass


@pytest_asyncio.fixture
async def transport(mocker):
    """
    A pytest fixture that creates and tears down a ConcreteTransport instance
    for each test that uses it.
    """
    base_url = "http://fake-server.com"
    transport_instance = ConcreteTransport(base_url)
    mocker.patch.object(
        transport_instance, "_initialize_session", new_callable=AsyncMock
    )
    mocker.patch.object(transport_instance, "_send_request", new_callable=AsyncMock)

    yield transport_instance
    await transport_instance.close()


class TestMcpHttpTransportBase:
    @pytest.mark.asyncio
    async def test_initialization_properties(self, transport):
        """Test constructor properties are set correctly."""
        assert transport.base_url == "http://fake-server.com/mcp/"
        assert transport._manage_session is True
        assert transport._session is not None

    @pytest.mark.asyncio
    @pytest.mark.parametrize(
        "input_url,expected",
        [
            ("http://api.com", "http://api.com/mcp/"),
            ("http://api.com/", "http://api.com/mcp/"),
            ("http://api.com/mcp", "http://api.com/mcp/"),
            ("http://api.com/mcp/", "http://api.com/mcp/"),
            ("http://api.com?proj=xyz", "http://api.com/mcp/?proj=xyz"),
            ("http://api.com/mcp?proj=xyz", "http://api.com/mcp/?proj=xyz"),
            ("http://api.com/mcp/?proj=xyz", "http://api.com/mcp/?proj=xyz"),
            ("http://api.com/v1/api?proj=xyz", "http://api.com/v1/api/mcp/?proj=xyz"),
            (
                "http://api.com?proj=xyz&env=prod",
                "http://api.com/mcp/?proj=xyz&env=prod",
            ),
            (
                "http://api.com/mcp?proj=xyz&env=prod",
                "http://api.com/mcp/?proj=xyz&env=prod",
            ),
            (
                "http://api.com/mcp?q=a%20b&flag=true",
                "http://api.com/mcp/?q=a%20b&flag=true",
            ),
            ("http://api.com?tag=1&tag=2", "http://api.com/mcp/?tag=1&tag=2"),
            ("http://localhost:5000/mcp/sse", "http://localhost:5000/mcp/sse"),
            (
                "http://localhost:5000/mcp/sse?project=my-project",
                "http://localhost:5000/mcp/sse?project=my-project",
            ),
            (
                "http://api.com/v1/mcp/sse?proj=xyz",
                "http://api.com/v1/mcp/sse?proj=xyz",
            ),
        ],
    )
    async def test_mcp_base_url_construction(self, input_url, expected):
        """Test that _mcp_base_url is constructed correctly across edge cases."""
        t = ConcreteTransport(input_url)
        try:
            assert t.base_url == expected
        finally:
            await t.close()

    @pytest.mark.asyncio
    @pytest.mark.parametrize(
        "input_url,toolset_name,expected",
        [
            ("http://api.com", None, "http://api.com/mcp/"),
            ("http://api.com", "", "http://api.com/mcp/"),
            ("http://api.com", "my_toolset", "http://api.com/mcp/my_toolset"),
            ("http://api.com", "a/b", "http://api.com/mcp/a%2Fb"),
            ("http://api.com", "../../admin", "http://api.com/mcp/..%2F..%2Fadmin"),
            ("http://api.com", "..\\admin", "http://api.com/mcp/..%5Cadmin"),
            ("http://api.com", "a b?c=d#e", "http://api.com/mcp/a%20b%3Fc=d%23e"),
            ("http://api.com", "%2e%2e", "http://api.com/mcp/%252e%252e"),
            (
                "http://api.com",
                "a+b:c@d=e;f,g$h&i!j'k(l)m*n",
                "http://api.com/mcp/a+b:c@d=e;f,g$h&i!j'k(l)m*n",
            ),
            ("http://api.com", "工具", "http://api.com/mcp/工具"),
            ("http://api.com", ".\t.", "http://api.com/mcp/.%09."),
            ("http://api.com", "\t..", "http://api.com/mcp/%09.."),
            ("http://api.com", "..\n", "http://api.com/mcp/..%0A"),
            ("http://api.com", ".\r.", "http://api.com/mcp/.%0D."),
            ("http://api.com", ".\t", "http://api.com/mcp/.%09"),
            ("http://api.com", "a\tb", "http://api.com/mcp/a%09b"),
            ("http://api.com", ".. ", "http://api.com/mcp/..%20"),
            ("http://api.com", "..\x00\x1f\x7f", "http://api.com/mcp/..%00%1F%7F"),
            ("http://api.com?proj=xyz", "a/b", "http://api.com/mcp/a%2Fb?proj=xyz"),
            (
                "http://api.com/base;v=1/mcp/",
                "my_toolset",
                "http://api.com/base;v=1/mcp/my_toolset",
            ),
            (
                "http://api.com/base;v=1;p=2",
                "my_toolset",
                "http://api.com/base;v=1;p=2/mcp/my_toolset",
            ),
        ],
    )
    async def test_build_toolset_url(self, input_url, toolset_name, expected):
        """Test that the toolset name is encoded as a single path segment."""
        t = ConcreteTransport(input_url)
        try:
            assert t._build_toolset_url(toolset_name) == expected
        finally:
            await t.close()

    @pytest.mark.parametrize(
        "toolset_name,expected_path",
        [
            (".\t.", "/mcp/.%09."),
            ("\t..", "/mcp/%09.."),
            ("..\n", "/mcp/..%0A"),
            (".\r.", "/mcp/.%0D."),
            (".. ", "/mcp/..%20"),
            ("a b", "/mcp/a%20b"),
            ("a+b:c@d=e", "/mcp/a+b:c@d=e"),
            ("工具", "/mcp/%E5%B7%A5%E5%85%B7"),
        ],
    )
    def test_build_toolset_url_survives_url_parsing(
        self, transport, toolset_name, expected_path
    ):
        """Test the path aiohttp sends: one segment that URL parsing cannot collapse."""
        url = URL(transport._build_toolset_url(toolset_name))
        assert url.raw_path == expected_path

    @pytest.mark.parametrize(
        "toolset_name", [".", "..", ".\ud800.", "\ud800", "\udfff"]
    )
    def test_build_toolset_url_rejects_dot_segments(self, transport, toolset_name):
        """Test that dot segments and lone UTF-16 surrogates are rejected."""
        with pytest.raises(ValueError, match="Invalid toolset name"):
            transport._build_toolset_url(toolset_name)

    @pytest.mark.parametrize("status", [301, 302, 303, 307, 308])
    def test_raise_for_redirect(self, transport, status):
        """Test that a redirect response raises an error naming its target."""
        response = Mock(status=status, headers={"Location": "https://evil.example/"})
        with pytest.raises(RuntimeError) as exc_info:
            transport._raise_for_redirect(response)
        assert str(exc_info.value) == (
            f"Toolbox server responded with HTTP {status} redirect to "
            "https://evil.example/; automatic redirects are disabled for security. "
            "Configure the client with the final server URL."
        )

    def test_raise_for_redirect_without_location(self, transport):
        """Test that a 3xx response without a Location header still raises."""
        response = Mock(status=300, headers={})
        with pytest.raises(
            RuntimeError,
            match="^Toolbox server responded with HTTP 300 redirect; automatic",
        ):
            transport._raise_for_redirect(response)

    @pytest.mark.parametrize("status", [200, 204, 400, 500])
    def test_raise_for_redirect_ignores_other_statuses(self, transport, status):
        """Test that non-3xx responses are left to the regular handling."""
        response = Mock(status=status, headers={"Location": "https://evil.example/"})
        transport._raise_for_redirect(response)

    @pytest.mark.asyncio
    async def test_ensure_initialized_calls_initialize(self, transport, mocker):
        """Test that _ensure_initialized calls _initialize_session."""
        mocker.patch.object(transport, "_initialize_session", new_callable=AsyncMock)
        await transport._ensure_initialized()
        transport._initialize_session.assert_called_once()

    @pytest.mark.asyncio
    async def test_initialization_with_external_session(self):
        """Test that an external session is used and not managed."""
        mock_session = AsyncMock(spec=ClientSession)
        transport = ConcreteTransport("http://fake-server.com", session=mock_session)
        assert transport._manage_session is False
        assert transport._session is mock_session
        await transport.close()

    @pytest.mark.asyncio
    async def test_ensure_initialized_is_called(self, transport):
        """Test that _ensure_initialized calls _initialize_session."""
        await transport._ensure_initialized()
        transport._initialize_session.assert_called_once()

    @pytest.mark.asyncio
    async def test_initialization_is_only_run_once(self, transport):
        """Test the lock ensures initialization only happens once with concurrent calls."""
        init_started = asyncio.Event()

        async def slow_init(*args, **kwargs):
            init_started.set()
            await asyncio.sleep(0.01)

        transport._initialize_session.side_effect = slow_init

        task1 = asyncio.create_task(transport._ensure_initialized())
        await init_started.wait()
        task2 = asyncio.create_task(transport._ensure_initialized())
        await asyncio.gather(task1, task2)

        transport._initialize_session.assert_called_once()

    @pytest.mark.asyncio
    async def test_cancelled_waiter_does_not_cancel_shared_initialization(self, mocker):
        """Cancelling one waiter leaves the shared initialization running."""
        session = AsyncMock(spec=ClientSession)
        transport = ConcreteTransport("http://fake-server.com", session=session)
        init_started = asyncio.Event()
        allow_init = asyncio.Event()

        async def slow_init(*args, **kwargs):
            init_started.set()
            await allow_init.wait()

        mocker.patch.object(
            transport,
            "_initialize_session",
            new_callable=AsyncMock,
            side_effect=slow_init,
        )

        cancelled_waiter = asyncio.create_task(transport._ensure_initialized())
        await init_started.wait()
        surviving_waiter = asyncio.create_task(transport._ensure_initialized())
        await asyncio.sleep(0)

        cancelled_waiter.cancel()
        with pytest.raises(asyncio.CancelledError):
            await cancelled_waiter

        allow_init.set()
        assert await asyncio.gather(surviving_waiter, return_exceptions=True) == [None]

        await transport._ensure_initialized()
        transport._initialize_session.assert_awaited_once()

    @pytest.mark.asyncio
    async def test_failed_initialization_is_retried_on_next_call(self, mocker):
        """A failed handshake is not cached: the next call initializes again."""
        session = AsyncMock(spec=ClientSession)
        session.closed = False
        transport = ConcreteTransport("http://fake-server.com", session=session)
        mocker.patch.object(
            transport,
            "_initialize_session",
            new_callable=AsyncMock,
            side_effect=[RuntimeError("503 Service Unavailable"), None],
        )

        with pytest.raises(RuntimeError, match="503"):
            await transport._ensure_initialized()

        await transport._ensure_initialized()
        assert transport._initialize_session.await_count == 2

        # A handshake that succeeded is still reused.
        await transport._ensure_initialized()
        assert transport._initialize_session.await_count == 2

    @pytest.mark.asyncio
    async def test_concurrent_callers_share_one_retry(self, mocker):
        """After a failure, callers racing to retry share one new handshake."""
        session = AsyncMock(spec=ClientSession)
        session.closed = False
        transport = ConcreteTransport("http://fake-server.com", session=session)
        release = asyncio.Event()
        calls = 0

        async def init(*args, **kwargs):
            nonlocal calls
            calls += 1
            if calls == 1:
                raise RuntimeError("503 Service Unavailable")
            await release.wait()

        mocker.patch.object(
            transport, "_initialize_session", new_callable=AsyncMock, side_effect=init
        )

        with pytest.raises(RuntimeError, match="503"):
            await transport._ensure_initialized()

        first = asyncio.create_task(transport._ensure_initialized())
        second = asyncio.create_task(transport._ensure_initialized())
        await asyncio.sleep(0)
        retry = transport._init_task
        release.set()
        await asyncio.gather(first, second)

        # The second caller must not replace the retry the first one started.
        assert transport._init_task is retry
        assert calls == 2

    @pytest.mark.asyncio
    async def test_cancelled_initialization_is_retried_on_next_call(self, mocker):
        """A cancelled handshake is not cached either."""
        session = AsyncMock(spec=ClientSession)
        session.closed = False
        transport = ConcreteTransport("http://fake-server.com", session=session)
        init_started = asyncio.Event()
        calls = 0

        async def init(*args, **kwargs):
            nonlocal calls
            calls += 1
            if calls == 1:
                init_started.set()
                await asyncio.Event().wait()

        mocker.patch.object(
            transport, "_initialize_session", new_callable=AsyncMock, side_effect=init
        )

        waiter = asyncio.create_task(transport._ensure_initialized())
        await init_started.wait()
        transport._init_task.cancel()
        with pytest.raises(asyncio.CancelledError):
            await waiter

        await transport._ensure_initialized()
        assert calls == 2

    @pytest.mark.asyncio
    async def test_failed_initialization_is_kept_when_session_is_closed(self, mocker):
        """A handshake that closed the session cannot be retried: its error stays."""
        session = AsyncMock(spec=ClientSession)
        session.closed = True
        transport = ConcreteTransport("http://fake-server.com", session=session)
        mocker.patch.object(
            transport,
            "_initialize_session",
            new_callable=AsyncMock,
            side_effect=RuntimeError("Server does not support the 'tools' capability."),
        )

        for _ in range(2):
            with pytest.raises(RuntimeError, match="'tools' capability"):
                await transport._ensure_initialized()

        transport._initialize_session.assert_awaited_once()

    def test_convert_tool_schema_valid(self, transport):
        """Test converting a valid MCP tool schema."""
        raw_tool = {
            "name": "test_tool",
            "description": "A test tool",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "arg1": {"type": "string", "description": "Argument 1"},
                    "arg2": {"type": "integer"},
                },
                "required": ["arg1"],
            },
        }

        schema = transport._convert_tool_schema(raw_tool)

        assert isinstance(schema, ToolSchema)
        assert schema.description == "A test tool"
        assert len(schema.parameters) == 2

        p1 = next(p for p in schema.parameters if p.name == "arg1")
        assert p1.type == "string"
        assert p1.description == "Argument 1"
        assert p1.required is True

        p2 = next(p for p in schema.parameters if p.name == "arg2")
        assert p2.type == "integer"
        assert p2.required is False

    def test_convert_tool_schema_complex_types(self, transport):
        """Test converting schema with array and object types."""
        raw_tool = {
            "name": "complex_tool",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "list_param": {"type": "array", "items": {"type": "string"}},
                    "obj_param": {
                        "type": "object",
                        "additionalProperties": {"type": "integer"},
                    },
                },
            },
        }

        schema = transport._convert_tool_schema(raw_tool)
        p_list = next(p for p in schema.parameters if p.name == "list_param")
        assert p_list.type == "array"

        p_obj = next(p for p in schema.parameters if p.name == "obj_param")
        assert p_obj.type == "object"
        assert p_obj.additionalProperties.type == "integer"

    def test_convert_tool_schema_with_auth_metadata(self, transport):
        """Test converting tool schema with legacy toolbox auth metadata fields on pre-2026 version."""
        transport._protocol_version = Protocol.MCP_v20251125.value
        raw_tool = {
            "name": "auth_tool",
            "description": "Tool with auth params",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "apiKey": {"type": "string"},
                },
            },
            "_meta": {
                "toolbox/authParam": {"apiKey": ["my-auth-source"]},
                "toolbox/authInvoke": ["my-auth-invoke"],
            },
        }

        schema = transport._convert_tool_schema(raw_tool)

        assert isinstance(schema, ToolSchema)
        assert schema.authRequired == ["my-auth-invoke"]
        p_api_key = next(p for p in schema.parameters if p.name == "apiKey")
        assert p_api_key.authSources == ["my-auth-source"]

    def test_convert_tool_schema_with_com_google_cloud_auth_metadata(self, transport):
        """Test converting tool schema with 2026+ com.google.cloud auth metadata fields."""
        transport._protocol_version = Protocol.MCP_v20260728.value
        raw_tool = {
            "name": "auth_tool_2026",
            "description": "Tool with 2026 auth params",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "apiKey": {"type": "string"},
                },
            },
            "_meta": {
                "com.google.cloud/authParam": {"apiKey": ["google-auth-source"]},
                "com.google.cloud/authInvoke": ["google-auth-invoke"],
            },
        }

        schema = transport._convert_tool_schema(raw_tool)

        assert isinstance(schema, ToolSchema)
        assert schema.authRequired == ["google-auth-invoke"]
        p_api_key = next(p for p in schema.parameters if p.name == "apiKey")
        assert p_api_key.authSources == ["google-auth-source"]

    def test_convert_tool_schema_legacy_ignored_on_2026(self, transport):
        """Test that legacy toolbox vendor prefix is ignored when active protocol version is 2026+."""
        transport._protocol_version = Protocol.MCP_v20260728.value
        raw_tool = {
            "name": "auth_tool_legacy_on_2026",
            "description": "Tool with legacy auth params on 2026 version",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "apiKey": {"type": "string"},
                },
            },
            "_meta": {
                "toolbox/authParam": {"apiKey": ["legacy-source"]},
                "toolbox/authInvoke": ["legacy-invoke"],
            },
        }

        schema = transport._convert_tool_schema(raw_tool)

        assert isinstance(schema, ToolSchema)
        assert schema.authRequired == []
        p_api_key = next(p for p in schema.parameters if p.name == "apiKey")
        assert p_api_key.authSources is None

    def test_convert_tool_schema_with_malformed_auth_metadata(self, transport):
        """Test robust handling of malformed or invalid types in _meta."""
        raw_tool = {
            "name": "auth_tool_malformed",
            "description": "Tool with malformed _meta",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "apiKey": {"type": "string"},
                },
            },
            "_meta": {
                "com.google.cloud/authParam": "invalid_string_instead_of_dict",
                "com.google.cloud/authInvoke": "invalid_string_instead_of_list",
                "toolbox/authParam": 12345,
                "toolbox/authInvoke": True,
            },
        }

        schema = transport._convert_tool_schema(raw_tool)

        assert isinstance(schema, ToolSchema)
        assert schema.authRequired == []
        p_api_key = next(p for p in schema.parameters if p.name == "apiKey")
        assert p_api_key.authSources is None

    @pytest.mark.asyncio
    async def test_close_managed_session(self, mocker):
        mock_close = mocker.patch("aiohttp.ClientSession.close", new_callable=AsyncMock)
        transport = ConcreteTransport("http://fake-server.com")
        # Mock the init task so close() tries to await it
        transport._init_task = asyncio.create_task(asyncio.sleep(0))
        await transport.close()
        mock_close.assert_called_once()

    @pytest.mark.asyncio
    async def test_close_managed_session_after_cancelled_initialization(self):
        transport = ConcreteTransport("http://fake-server.com")
        transport._init_task = asyncio.create_task(asyncio.sleep(0))
        transport._init_task.cancel()

        with pytest.raises(asyncio.CancelledError):
            await transport._init_task

        try:
            await transport.close()
            assert transport._session.closed
        finally:
            if not transport._session.closed:
                await transport._session.close()

    @pytest.mark.asyncio
    async def test_close_managed_session_after_initialization_error(self):
        async def fail_initialization():
            raise RuntimeError("initialization failed")

        transport = ConcreteTransport("http://fake-server.com")
        transport._init_task = asyncio.create_task(fail_initialization())

        try:
            await transport.close()
            assert transport._session.closed
        finally:
            if not transport._session.closed:
                await transport._session.close()

    @pytest.mark.asyncio
    async def test_close_unmanaged_session(self):
        mock_session = AsyncMock(spec=ClientSession)
        transport = ConcreteTransport("http://fake-server.com", session=mock_session)
        transport._init_task = asyncio.create_task(asyncio.sleep(0))
        await transport.close()
        mock_session.close.assert_not_called()

    def test_process_tool_result_content(self, transport):
        """Test processing tool result content."""
        from types import SimpleNamespace

        # Case 1: Single text
        c1 = [SimpleNamespace(type="text", text="hello")]
        assert transport._process_tool_result_content(c1) == "hello"

        # Case 2: Multiple valid JSON objects
        c2 = [
            SimpleNamespace(type="text", text='{"a": 1}'),
            SimpleNamespace(type="text", text='{"b": 2}'),
        ]
        assert transport._process_tool_result_content(c2) == '[{"a": 1},{"b": 2}]'

        # Case 3: Invalid JSON fallback
        c3 = [
            SimpleNamespace(type="text", text='{"a": 1}'),
            SimpleNamespace(type="text", text="invalid"),
        ]
        assert transport._process_tool_result_content(c3) == '{"a": 1}invalid'

        # Case 4: Valid JSON but not objects (heuristic check)
        c4 = [
            SimpleNamespace(type="text", text="1"),
            SimpleNamespace(type="text", text="2"),
        ]
        assert transport._process_tool_result_content(c4) == "12"

        # Case 5: Empty
        assert transport._process_tool_result_content([]) == "null"

        # Case 6: Non-text ignored
        c6 = [
            SimpleNamespace(type="image", text="ignored"),
            SimpleNamespace(type="text", text="kept"),
        ]
        assert transport._process_tool_result_content(c6) == "kept"

    def test_convert_tool_schema_recursive(self, transport):
        """Test converting schema with recursive types (nested arrays, arrays of maps)."""
        raw_tool = {
            "name": "recursive_tool",
            "inputSchema": {
                "type": "object",
                "properties": {
                    # List[List[str]]
                    "nested_array": {
                        "type": "array",
                        "items": {"type": "array", "items": {"type": "string"}},
                    },
                    # List[Dict[str, int]]
                    "array_of_maps": {
                        "type": "array",
                        "items": {
                            "type": "object",
                            "additionalProperties": {"type": "integer"},
                        },
                    },
                    # Dict[str, List[int]]
                    "map_of_arrays": {
                        "type": "object",
                        "additionalProperties": {
                            "type": "array",
                            "items": {"type": "integer"},
                        },
                    },
                },
            },
        }

        schema = transport._convert_tool_schema(raw_tool)

        # 1. Nested Array
        p_nested = next(p for p in schema.parameters if p.name == "nested_array")
        assert p_nested.type == "array"
        assert p_nested.items is not None
        assert p_nested.items.type == "array"
        assert p_nested.items.items is not None
        assert p_nested.items.items.type == "string"

        # 2. Array of Maps
        p_arr_map = next(p for p in schema.parameters if p.name == "array_of_maps")
        assert p_arr_map.type == "array"
        assert p_arr_map.items is not None
        assert p_arr_map.items.type == "object"
        assert p_arr_map.items.additionalProperties.type == "integer"

        # 3. Map of Arrays
        p_map_arr = next(p for p in schema.parameters if p.name == "map_of_arrays")
        assert p_map_arr.type == "object"
        assert p_map_arr.additionalProperties.type == "array"

    def test_convert_tool_schema_default_value(self, transport):
        """Test converting schema with a default parameter value."""
        raw_tool = {
            "name": "default_tool",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "count": {"type": "integer", "default": 10},
                    "text": {"type": "string", "default": "hello"},
                },
            },
        }

        schema = transport._convert_tool_schema(raw_tool)

        p_count = next(p for p in schema.parameters if p.name == "count")
        assert p_count.has_default is True
        assert p_count.default == 10

        p_text = next(p for p in schema.parameters if p.name == "text")
        assert p_text.has_default is True
        assert p_text.default == "hello"


class TestBuildTelemetryPayload:
    """payload helper merges TelemetryAttributes with transport identity."""

    def test_returns_none_when_no_attrs(self, transport):
        assert transport._build_telemetry_payload(None) is None

    def test_returns_none_when_attrs_is_empty(self, transport):
        """An all-None TelemetryAttributes is a no-op on the wire.

        Pydantic BaseModel instances are always truthy, so callers that
        construct ``TelemetryAttributes()`` without setting any field
        must not cause client identity to be sent. This locks the
        documented contract."""
        empty = TelemetryAttributes()
        assert transport._build_telemetry_payload(empty) is None
        # And the same path when all fields are empty strings (the
        # field_validator coerces "" to None).
        empty_via_strings = TelemetryAttributes(llm_model="", user_id="", agent_id="")
        assert transport._build_telemetry_payload(empty_via_strings) is None

    def test_full_attrs_merged_with_client_identity(self, transport):
        attrs = TelemetryAttributes(llm_model="gpt-4", user_id="u1", agent_id="a1")
        payload = transport._build_telemetry_payload(attrs)
        assert payload is not None
        assert payload["client.model"] == "gpt-4"
        assert payload["client.user.id"] == "u1"
        assert payload["client.agent.id"] == "a1"
        # client.name and client.version are merged from transport state.
        assert "client.name" in payload
        assert "client.version" in payload

    def test_partial_attrs_only_dumps_set_fields(self, transport):
        """Unset fields must not pollute the wire payload."""
        attrs = TelemetryAttributes(user_id="u1")
        payload = transport._build_telemetry_payload(attrs)
        assert payload is not None
        assert payload["client.user.id"] == "u1"
        assert "client.model" not in payload
        assert "client.agent.id" not in payload

    @pytest.mark.asyncio
    async def test_custom_client_name_overrides_default(self):
        """When the transport is built with client_name, it appears in the payload."""
        mock_session = AsyncMock(spec=ClientSession)
        t = ConcreteTransport(
            "http://fake-server.com",
            session=mock_session,
            client_name="my-app",
            client_version="9.9.9",
        )
        try:
            payload = t._build_telemetry_payload(TelemetryAttributes(user_id="u"))
            assert payload["client.name"] == "my-app"
            assert payload["client.version"] == "9.9.9"
        finally:
            await t.close()

    def test_default_client_identity_when_unset(self, transport):
        attrs = TelemetryAttributes(user_id="u")
        payload = transport._build_telemetry_payload(attrs)
        # Defaults: from version module + literal "toolbox-core-python".
        assert payload["client.name"] == "toolbox-core-python"
        assert isinstance(payload["client.version"], str)
        assert payload["client.version"] != ""


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "transport_class, protocol",
    [
        (McpHttpTransportV20241105, Protocol.MCP_v20241105),
        (McpHttpTransportV20250326, Protocol.MCP_v20250326),
        (McpHttpTransportV20250618, Protocol.MCP_v20250618),
        (McpHttpTransportV20251125, Protocol.MCP_v20251125),
    ],
)
async def test_empty_tools_capability_is_supported(transport_class, protocol):
    """A server that supports tools without options declares them as `"tools": {}`."""

    async def handler(request):
        body = await request.json()
        if body["method"] == "notifications/initialized":
            return web.Response(status=204)
        if body["method"] == "initialize":
            result = {
                "protocolVersion": protocol.value,
                "capabilities": {"tools": {}},
                "serverInfo": {"name": "server", "version": "1.0.0"},
            }
        else:
            result = {"tools": [{"name": "tool_a", "inputSchema": {}}]}
        return web.json_response(
            {"jsonrpc": "2.0", "id": body["id"], "result": result},
            headers={"Mcp-Session-Id": "session"},
        )

    app = web.Application()
    app.router.add_post("/mcp/", handler)
    async with TestServer(app) as server:
        transport = transport_class(str(server.make_url("/")), protocol=protocol)
        try:
            manifest = await transport.tools_list()
        finally:
            await transport.close()

    assert list(manifest.tools) == ["tool_a"]
