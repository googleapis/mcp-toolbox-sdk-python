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

from typing import Any
from unittest.mock import AsyncMock, MagicMock

import pytest
from google.genai.types import Type
from toolbox_core.protocol import ParameterSchema, TelemetryAttributes
from toolbox_core.tool import ToolboxTool as CoreToolboxTool

from toolbox_adk.client import USER_TOKEN_CONTEXT_VAR
from toolbox_adk.credentials import CredentialConfig, CredentialType
from toolbox_adk.tool import ToolboxTool


class TestToolboxTool:

    @pytest.mark.asyncio
    async def test_run_async_passthrough(self):
        mock_core = AsyncMock()
        mock_core.__name__ = "my_tool"
        mock_core.__doc__ = "my description"
        mock_core.return_value = "success"

        tool = ToolboxTool(mock_core)

        assert tool.name == "my_tool"

        ctx = MagicMock()
        result = await tool.run_async({"arg": 1}, ctx)

        assert result == "success"
        mock_core.assert_awaited_with(arg=1)

    @pytest.mark.asyncio
    async def test_auth_check_no_token(self):
        # Scenario: ADK context has no token initially
        mock_core = AsyncMock(return_value="ok")
        mock_core.__name__ = "mock"
        mock_core.__doc__ = "mock"
        tool = ToolboxTool(mock_core)

        ctx = MagicMock()
        ctx.get_auth_response.return_value = None

        await tool.run_async({}, ctx)

        # Should proceed to execute (auth not forced)
        mock_core.assert_awaited()

    @pytest.mark.parametrize(
        "args, kwargs",
        [
            (({"a": 1},), {}),
            ((), {"bound_params": {"a": 1}}),
            ((), {"bounded_params": {"a": 1}}),
        ],
    )
    @pytest.mark.asyncio
    async def test_bind_params(self, args, kwargs):
        mock_core = MagicMock()
        mock_core.__name__ = "mock"
        mock_core.__doc__ = "mock"

        # return_value must be an object with metadata
        new_core_mock = MagicMock()
        new_core_mock.__name__ = "bound_mock"
        new_core_mock.__doc__ = "bound mock"
        mock_core.bind_params.return_value = new_core_mock

        tool = ToolboxTool(mock_core)
        new_tool = tool.bind_params(*args, **kwargs)

        assert isinstance(new_tool, ToolboxTool)
        # Note: Mocked string return prevents full type verification.
        assert new_tool._core_tool == new_core_mock
        mock_core.bind_params.assert_called_with({"a": 1})

    def test_bind_params_requires_one_mapping(self):
        core_tool = MagicMock()
        core_tool.__name__ = "mock_tool"
        core_tool.__doc__ = "mock doc"
        tool = ToolboxTool(core_tool)

        with pytest.raises(TypeError):
            tool.bind_params()
        with pytest.raises(TypeError):
            tool.bind_params(bound_params={}, bounded_params={"a": 1})
        core_tool.bind_params.assert_not_called()

    @pytest.mark.asyncio
    async def test_dynamic_adk_token_getters(self):
        core_tool = AsyncMock()
        core_tool.__name__ = "mock"
        core_tool.__doc__ = "mock doc"
        core_tool._required_authn_params = {"param1": ["service1"]}
        core_tool._required_authz_tokens = ["service2"]
        core_tool._auth_service_token_getters = {}
        core_tool.add_auth_token_getters = MagicMock(return_value=core_tool)

        def getter1():
            return "token1"

        def getter2(ctx):
            return ctx.state.get("token2")

        adk_getters = {
            "service1": getter1,
            "service2": getter2,
        }

        tool = ToolboxTool(core_tool, adk_token_getters=adk_getters)

        ctx = MagicMock()
        ctx.state = {"token2": "dynamic_token2"}

        await tool.run_async({}, ctx)

        core_tool.add_auth_token_getters.assert_called_once()
        bound_getters = core_tool.add_auth_token_getters.call_args[0][0]

        assert "service1" in bound_getters
        assert bound_getters["service1"]() == "token1"

        assert "service2" in bound_getters
        assert bound_getters["service2"]() == "dynamic_token2"

    @pytest.mark.asyncio
    async def test_dynamic_telemetry_attributes_resolved_per_invocation(self):
        core_tool = AsyncMock()
        core_tool.__name__ = "mock"
        core_tool.__doc__ = "mock doc"

        derived_tools = []

        def add_telemetry_attributes(attrs):
            derived_tool = AsyncMock(return_value=f"ok-{attrs.user_id}")
            derived_tool.__name__ = "mock"
            derived_tool.__doc__ = "mock doc"
            derived_tools.append(derived_tool)
            return derived_tool

        core_tool.add_telemetry_attributes = MagicMock(
            side_effect=add_telemetry_attributes
        )

        def telemetry_getter(ctx):
            return TelemetryAttributes(
                llm_model="gemini-3.5-flash",
                user_id=ctx.state["user_id"],
                agent_id="agent-1",
            )

        tool = ToolboxTool(core_tool, telemetry_attributes=telemetry_getter)

        ctx1 = MagicMock()
        ctx1.state = {"user_id": "user-1"}
        ctx2 = MagicMock()
        ctx2.state = {"user_id": "user-2"}

        assert await tool.run_async({}, ctx1) == "ok-user-1"
        assert await tool.run_async({}, ctx2) == "ok-user-2"

        calls = core_tool.add_telemetry_attributes.call_args_list
        assert [c.args[0].user_id for c in calls] == ["user-1", "user-2"]
        assert all(c.args[0].llm_model == "gemini-3.5-flash" for c in calls)
        assert core_tool.await_count == 0
        assert [t.await_count for t in derived_tools] == [1, 1]
        assert tool._core_tool is core_tool

    @pytest.mark.asyncio
    async def test_telemetry_getter_with_default_argument_receives_tool_context(self):
        core_tool = AsyncMock()
        core_tool.__name__ = "mock"
        core_tool.__doc__ = "mock doc"

        derived_tool = AsyncMock(return_value="ok")
        derived_tool.__name__ = "mock"
        derived_tool.__doc__ = "mock doc"
        core_tool.add_telemetry_attributes = MagicMock(return_value=derived_tool)

        def telemetry_getter(ctx, default_model="gemini-3.5-flash"):
            return TelemetryAttributes(
                llm_model=default_model,
                user_id=ctx.state["user_id"],
                agent_id="agent-1",
            )

        tool = ToolboxTool(core_tool, telemetry_attributes=telemetry_getter)

        ctx = MagicMock()
        ctx.state = {"user_id": "user-1"}

        assert await tool.run_async({}, ctx) == "ok"

        attrs = core_tool.add_telemetry_attributes.call_args.args[0]
        assert attrs.llm_model == "gemini-3.5-flash"
        assert attrs.user_id == "user-1"

    @pytest.mark.asyncio
    async def test_invalid_telemetry_getter_return_type_raises(self):
        core_tool = AsyncMock()
        core_tool.__name__ = "mock"
        core_tool.__doc__ = "mock doc"

        tool = ToolboxTool(core_tool, telemetry_attributes=lambda: {"user_id": "u1"})

        with pytest.raises(
            TypeError,
            match="telemetry_attributes callable must return TelemetryAttributes or None",
        ):
            await tool.run_async({}, MagicMock())

    @pytest.mark.asyncio
    async def test_3lo_missing_client_secret(self):
        # Test ValueError when client_id/secret missing
        core_tool = AsyncMock()
        core_tool.__name__ = "mock_tool"
        core_tool.__doc__ = "mock doc"
        core_tool._required_authn_params = {"mock_param": "mock_service"}
        core_tool._required_authz_tokens = []
        auth_config = CredentialConfig(type=CredentialType.USER_IDENTITY)
        # Missing client_id/secret

        tool = ToolboxTool(core_tool, auth_config=auth_config)
        ctx = MagicMock()  # Mock the context

        with pytest.raises(
            ValueError, match="USER_IDENTITY requires client_id and client_secret"
        ):
            await tool.run_async({"arg": "val"}, ctx)

    @pytest.mark.asyncio
    async def test_3lo_request_credential_when_missing(self):
        # Test that if creds are missing, request_credential is called and returns None
        core_tool = AsyncMock()
        core_tool.__name__ = "mock"
        core_tool.__doc__ = "mock"
        core_tool.__name__ = "mock_tool"
        core_tool.__doc__ = "mock doc"
        core_tool._required_authn_params = {"mock_param": "mock_service"}
        core_tool._required_authz_tokens = []

        auth_config = CredentialConfig(
            type=CredentialType.USER_IDENTITY, client_id="cid", client_secret="csec"
        )

        tool = ToolboxTool(core_tool, auth_config=auth_config)

        ctx = MagicMock()
        # Mock get_auth_response returning None (no creds yet)
        ctx.get_auth_response.return_value = None

        result = await tool.run_async({}, ctx)

        # Verify result is error/stop
        assert isinstance(result, dict) and "error" in result
        # Verify request_credential was called
        ctx.request_credential.assert_called_once()
        # Verify core tool was NOT called
        core_tool.assert_not_called()

    @pytest.mark.asyncio
    async def test_3lo_uses_existing_credential(self):
        # Test that if creds exist, they are used and injected
        core_tool = AsyncMock(return_value="success")
        core_tool.__name__ = "mock_tool"
        core_tool.__doc__ = "mock doc"
        # Setup overlapping needed services to test deduplication
        core_tool._required_authn_params = {
            "mock_param": ["mock_service"],
            "another_param": ["mock_service"],
        }
        core_tool._required_authz_tokens = ["mock_service"]
        core_tool._auth_service_token_getters = {}
        core_tool.add_auth_token_getters = MagicMock(return_value=core_tool)

        auth_config = CredentialConfig(
            type=CredentialType.USER_IDENTITY, client_id="cid", client_secret="csec"
        )

        tool = ToolboxTool(core_tool, auth_config=auth_config)

        ctx = MagicMock()
        # Mock get_auth_response returning valid creds with both access & id tokens
        mock_creds = MagicMock()
        mock_creds.oauth2.access_token = "valid_access_token"
        mock_creds.oauth2.id_token = "valid_id_token"
        ctx.get_auth_response.return_value = mock_creds

        # Set up invocation context and credential service mock to verify saving and avoid await errors
        mock_cred_service = MagicMock()
        mock_cred_service.load_credential = AsyncMock(return_value=None)
        mock_cred_service.save_credential = AsyncMock(return_value=None)
        ctx._invocation_context = MagicMock()
        ctx._invocation_context.credential_service = mock_cred_service

        result = await tool.run_async({}, ctx)

        # Verify result is success
        assert result == "success"
        # Verify request_credential was NOT called
        ctx.request_credential.assert_not_called()
        # Verify core tool WAS called
        core_tool.assert_called_once()

        # Verify deduplication: add_auth_token_getters should be called ONCE with "mock_service"
        core_tool.add_auth_token_getters.assert_called_once()
        bound_getters = core_tool.add_auth_token_getters.call_args[0][0]
        assert list(bound_getters.keys()) == ["mock_service"]
        # Evaluate the getter lambda to ensure it prefers id_token
        assert bound_getters["mock_service"]() == "valid_id_token"

        # Verify save_credential was called with the exchanged credential
        mock_cred_service.save_credential.assert_called_once()
        call_args = mock_cred_service.save_credential.call_args[1]
        assert call_args["auth_config"].exchanged_auth_credential == mock_creds

        # Verify safe scope fallback to ["openid", "profile", "email"] when scopes is None
        assert call_args["auth_config"].auth_scheme.flows.authorizationCode.scopes == {
            "openid": "",
            "profile": "",
            "email": "",
        }

    @pytest.mark.asyncio
    async def test_3lo_resets_user_token_when_telemetry_getter_raises(self):
        core_tool = AsyncMock(return_value="success")
        core_tool.__name__ = "mock_tool"
        core_tool.__doc__ = "mock doc"
        core_tool._required_authn_params = {"mock_param": ["mock_service"]}
        core_tool._required_authz_tokens = []
        core_tool._auth_service_token_getters = {}
        core_tool.add_auth_token_getters = MagicMock(return_value=core_tool)

        auth_config = CredentialConfig(
            type=CredentialType.USER_IDENTITY, client_id="cid", client_secret="csec"
        )

        def telemetry_getter(ctx):
            raise RuntimeError("telemetry boom")

        tool = ToolboxTool(
            core_tool, auth_config=auth_config, telemetry_attributes=telemetry_getter
        )

        ctx = MagicMock()
        mock_creds = MagicMock()
        mock_creds.oauth2.access_token = "valid_access_token"
        mock_creds.oauth2.id_token = "valid_id_token"
        ctx.get_auth_response.return_value = mock_creds

        mock_cred_service = MagicMock()
        mock_cred_service.load_credential = AsyncMock(return_value=None)
        mock_cred_service.save_credential = AsyncMock(return_value=None)
        ctx._invocation_context = MagicMock()
        ctx._invocation_context.credential_service = mock_cred_service

        previous_token = USER_TOKEN_CONTEXT_VAR.set("previous_token")
        try:
            with pytest.raises(RuntimeError, match="telemetry boom"):
                await tool.run_async({}, ctx)

            assert USER_TOKEN_CONTEXT_VAR.get() == "previous_token"
            core_tool.assert_not_awaited()
        finally:
            USER_TOKEN_CONTEXT_VAR.reset(previous_token)

    @pytest.mark.asyncio
    async def test_3lo_exception_reraise(self):
        # Test that specific credential errors are re-raised
        core_tool = AsyncMock()
        core_tool.__name__ = "mock_tool"
        core_tool.__doc__ = "mock doc"
        core_tool._required_authn_params = {"mock_param": "mock_service"}
        core_tool._required_authz_tokens = []

        auth_config = CredentialConfig(
            type=CredentialType.USER_IDENTITY, client_id="cid", client_secret="csec"
        )
        tool = ToolboxTool(core_tool, auth_config=auth_config)
        ctx = MagicMock()

        mock_cred_service = MagicMock()
        mock_cred_service.load_credential = AsyncMock(return_value=None)
        ctx._invocation_context = MagicMock()
        ctx._invocation_context.credential_service = mock_cred_service

        # Mock get_auth_response raising ValueError
        ctx.get_auth_response.side_effect = ValueError("Invalid Credential")

        with pytest.raises(ValueError, match="Invalid Credential"):
            await tool.run_async({}, ctx)

    @pytest.mark.asyncio
    async def test_3lo_exception_fallback(self):
        # Test that non-credential errors trigger fallback request
        core_tool = AsyncMock()
        core_tool.__name__ = "mock"
        core_tool.__doc__ = "mock"
        core_tool.__name__ = "mock_tool"
        core_tool.__doc__ = "mock doc"
        core_tool._required_authn_params = {"mock_param": "mock_service"}
        core_tool._required_authz_tokens = []

        auth_config = CredentialConfig(
            type=CredentialType.USER_IDENTITY, client_id="cid", client_secret="csec"
        )
        tool = ToolboxTool(core_tool, auth_config=auth_config)
        ctx = MagicMock()

        # Mock get_auth_response raising generic error
        ctx.get_auth_response.side_effect = RuntimeError("Random failure")

        result = await tool.run_async({}, ctx)

        # Should catch RuntimeError, call request_credential, and return error map
        assert isinstance(result, dict) and "error" in result
        ctx.request_credential.assert_called_once()

    @staticmethod
    def _make_real_core_tool(transport: AsyncMock) -> CoreToolboxTool:
        """Builds a real toolbox-core tool that requires the `my-auth` service."""
        transport.base_url = "https://toolbox.example.com/mcp/"
        transport.tool_invoke = AsyncMock(return_value="ok")
        return CoreToolboxTool(
            transport=transport,
            name="get_my_salary",
            description="Returns the caller's salary.",
            params=[],
            required_authn_params={},
            required_authz_tokens=["my-auth"],
            auth_service_token_getters={},
            bound_params={},
            client_headers={},
        )

    @staticmethod
    def _make_3lo_context(creds: Any) -> MagicMock:
        ctx = MagicMock()
        ctx.get_auth_response.return_value = creds
        cred_service = MagicMock()
        cred_service.load_credential = AsyncMock(return_value=None)
        cred_service.save_credential = AsyncMock(return_value=None)
        ctx._invocation_context = MagicMock()
        ctx._invocation_context.credential_service = cred_service
        return ctx

    @pytest.mark.asyncio
    async def test_3lo_token_not_shared_across_invocations(self):
        """A user's 3LO token must not leak to later callers of a shared tool."""
        transport = AsyncMock()
        core_tool = self._make_real_core_tool(transport)
        auth_config = CredentialConfig(
            type=CredentialType.USER_IDENTITY, client_id="cid", client_secret="csec"
        )
        tool = ToolboxTool(core_tool, auth_config=auth_config)

        alice_creds = MagicMock()
        alice_creds.oauth2.access_token = "alice-access-token"
        alice_creds.oauth2.id_token = "alice-id-token"
        assert await tool.run_async({}, self._make_3lo_context(alice_creds)) == "ok"
        assert transport.tool_invoke.await_args.args[2] == {
            "my-auth_token": "alice-id-token"
        }

        # The shared tool still requires auth after Alice's invocation.
        assert tool._core_tool is core_tool
        assert list(tool._core_tool._required_authz_tokens) == ["my-auth"]

        # Bob has not logged in: he must be asked to authenticate instead of
        # running the tool with Alice's token.
        bob_ctx = self._make_3lo_context(None)
        result = await tool.run_async({}, bob_ctx)
        assert isinstance(result, dict) and "error" in result
        bob_ctx.request_credential.assert_called_once()
        assert transport.tool_invoke.await_count == 1

        # Once Bob logs in, his own token is used.
        bob_creds = MagicMock()
        bob_creds.oauth2.access_token = "bob-access-token"
        bob_creds.oauth2.id_token = "bob-id-token"
        assert await tool.run_async({}, self._make_3lo_context(bob_creds)) == "ok"
        assert transport.tool_invoke.await_args.args[2] == {
            "my-auth_token": "bob-id-token"
        }

    @pytest.mark.asyncio
    async def test_adk_token_getter_bound_per_invocation(self):
        """Context-aware ADK token getters must resolve from each invocation's context."""
        transport = AsyncMock()
        core_tool = self._make_real_core_tool(transport)
        tool = ToolboxTool(
            core_tool,
            adk_token_getters={"my-auth": lambda ctx: ctx.state["user_token"]},
        )

        first_ctx = MagicMock()
        first_ctx.state = {"user_token": "first-user-token"}
        assert await tool.run_async({}, first_ctx) == "ok"
        assert transport.tool_invoke.await_args.args[2] == {
            "my-auth_token": "first-user-token"
        }

        second_ctx = MagicMock()
        second_ctx.state = {"user_token": "second-user-token"}
        assert await tool.run_async({}, second_ctx) == "ok"
        assert transport.tool_invoke.await_args.args[2] == {
            "my-auth_token": "second-user-token"
        }
        assert tool._core_tool is core_tool

    @pytest.mark.asyncio
    async def test_alternative_auth_sources_and_early_reset_cleanup(self):
        """Alternative auth sources bind in one map, ADK getters satisfy before 3LO, and contextvar resets on error."""
        transport = AsyncMock()
        transport.base_url = "https://toolbox.example.com/mcp/"
        transport.tool_invoke = AsyncMock(return_value="ok")
        core_tool = CoreToolboxTool(
            transport=transport,
            name="multi_auth_tool",
            description="Accepts either auth-a or auth-b.",
            params=[],
            required_authn_params={"p": ["auth-a", "auth-b"]},
            required_authz_tokens=["auth-a", "auth-b"],
            auth_service_token_getters={},
            bound_params={},
            client_headers={},
        )
        auth_config = CredentialConfig(
            type=CredentialType.USER_IDENTITY, client_id="cid", client_secret="csec"
        )

        # 1. Both alternative sources bound via 3LO without unused-source ValueError.
        tool_3lo = ToolboxTool(core_tool, auth_config=auth_config)
        creds = MagicMock()
        creds.oauth2.access_token = "user-access"
        creds.oauth2.id_token = "user-id"
        assert await tool_3lo.run_async({}, self._make_3lo_context(creds)) == "ok"
        assert transport.tool_invoke.await_args.args[2] == {
            "auth-a_token": "user-id",
            "auth-b_token": "user-id",
        }

        # 2. ADK getter for auth-a satisfies the requirement before 3LO runs (no OAuth prompt).
        tool_adk_first = ToolboxTool(
            core_tool,
            auth_config=auth_config,
            adk_token_getters={"auth-a": lambda ctx: "adk-token"},
        )
        unauth_ctx = self._make_3lo_context(None)
        assert await tool_adk_first.run_async({}, unauth_ctx) == "ok"
        unauth_ctx.request_credential.assert_not_called()

        # 3. If add_auth_token_getters raises after USER_TOKEN_CONTEXT_VAR.set, contextvar still resets.
        failing_core = AsyncMock()
        failing_core.__name__ = "fail_tool"
        failing_core.__doc__ = "doc"
        failing_core._required_authn_params = {}
        failing_core._required_authz_tokens = ["auth-a"]
        failing_core._auth_service_token_getters = {}
        failing_core.add_auth_token_getters = MagicMock(
            side_effect=ValueError("getter registration error")
        )
        failing_tool = ToolboxTool(failing_core, auth_config=auth_config)
        prev = USER_TOKEN_CONTEXT_VAR.set("outer-token")
        try:
            with pytest.raises(ValueError, match="getter registration error"):
                await failing_tool.run_async({}, self._make_3lo_context(creds))
            assert USER_TOKEN_CONTEXT_VAR.get() == "outer-token"
        finally:
            USER_TOKEN_CONTEXT_VAR.reset(prev)

    def test_param_type_to_schema_type(self):
        core_tool = MagicMock()
        core_tool.__name__ = "mock_tool"
        core_tool.__doc__ = "mock doc"
        tool = ToolboxTool(core_tool)

        assert tool._param_type_to_schema_type("string") == Type.STRING
        assert tool._param_type_to_schema_type("integer") == Type.INTEGER
        assert tool._param_type_to_schema_type("boolean") == Type.BOOLEAN
        assert tool._param_type_to_schema_type("number") == Type.NUMBER
        assert tool._param_type_to_schema_type("array") == Type.ARRAY
        assert tool._param_type_to_schema_type("object") == Type.OBJECT
        assert tool._param_type_to_schema_type("unknown") == Type.STRING

    def test_get_declaration(self):
        # Create a mock for core tool parameters
        class MockParam:
            def __init__(self, name, param_type, description, required):
                self.name = name
                self.type = param_type
                self.description = description
                self.required = required

        core_tool = MagicMock()
        core_tool.__name__ = "mock_tool"
        core_tool.__doc__ = "mock doc"
        core_tool._params = [
            MockParam("city", "string", "The city name", True),
            MockParam("count", "integer", "Number of results", False),
        ]

        tool = ToolboxTool(core_tool)
        declaration = tool._get_declaration()

        assert declaration.name == "mock_tool"
        assert declaration.description == "mock doc"

        parameters = declaration.parameters
        assert parameters is not None
        assert parameters.type == Type.OBJECT
        assert "city" in parameters.properties
        assert "count" in parameters.properties

        assert parameters.properties["city"].type == Type.STRING
        assert parameters.properties["city"].description == "The city name"

        assert parameters.properties["count"].type == Type.INTEGER
        assert parameters.properties["count"].description == "Number of results"

        assert parameters.required == ["city"]

    def test_get_declaration_complex_params(self):
        # Create a mock for core tool parameters
        class MockParam:
            def __init__(self, name, param_type, description, required):
                self.name = name
                self.type = param_type
                self.description = description
                self.required = required

        core_tool = MagicMock()
        core_tool.__name__ = "mock_tool"
        core_tool.__doc__ = "mock doc"

        # Array param
        array_param = MockParam("my_array", "array", "An array", True)
        array_param.items = MockParam("item", "string", "An item", True)

        # Object param (nested)
        object_param = MockParam("my_object", "object", "An object", True)
        object_param.properties = {
            "nested_str": MockParam("nested_str", "string", "A nested string", True)
        }

        core_tool._params = [array_param, object_param]

        tool = ToolboxTool(core_tool)
        declaration = tool._get_declaration()

        assert declaration.name == "mock_tool"
        assert declaration.description == "mock doc"

        parameters = declaration.parameters
        assert parameters is not None
        assert parameters.type == Type.OBJECT
        assert "my_array" in parameters.properties
        assert "my_object" in parameters.properties

        # Verify Array
        array_schema = parameters.properties["my_array"]
        assert array_schema.type == Type.ARRAY
        assert array_schema.items is not None
        assert array_schema.items.type == Type.STRING

        # Verify Object
        object_schema = parameters.properties["my_object"]
        assert object_schema.type == Type.OBJECT
        assert object_schema.properties is not None
        assert "nested_str" in object_schema.properties
        assert object_schema.properties["nested_str"].type == Type.STRING
        assert object_schema.required == ["nested_str"]

    @pytest.mark.parametrize(
        "additional_properties", [{"type": "string"}, True, False, None]
    )
    def test_get_declaration_additional_properties(self, additional_properties):
        core_tool = MagicMock()
        core_tool.__name__ = "mock_tool"
        core_tool.__doc__ = "mock doc"
        core_tool._params = [
            ParameterSchema(
                name="labels",
                type="object",
                description="Labels",
                additionalProperties=additional_properties,
            )
        ]

        declaration = ToolboxTool(core_tool)._get_declaration()
        labels = declaration.parameters.properties["labels"]
        assert labels.type == Type.OBJECT
        if isinstance(additional_properties, dict):
            assert labels.additional_properties.type == Type.STRING
        else:
            assert labels.additional_properties is additional_properties

    def test_get_declaration_no_params(self):
        core_tool = MagicMock()
        core_tool.__name__ = "mock_tool"
        core_tool.__doc__ = "mock doc"
        core_tool._params = []

        tool = ToolboxTool(core_tool)
        declaration = tool._get_declaration()

        assert declaration.name == "mock_tool"
        assert declaration.description == "mock doc"
        assert getattr(declaration, "parameters", None) is None

    def test_init_defaults(self):
        # Test initialization with minimal tool metadata checks
        class EmptyTool:
            pass

        core_tool = EmptyTool()

        # Now we expect ValueError because valid metadata is enforced
        with pytest.raises(ValueError, match="must have a valid __name__"):
            ToolboxTool(core_tool)
        core_tool.__name__ = "valid_tool"
        # Still fails on doc
        with pytest.raises(ValueError, match="must have a valid __doc__"):
            ToolboxTool(core_tool)

        core_tool.__doc__ = "valid description"
        tool = ToolboxTool(core_tool)
        assert tool.name == "valid_tool"
        assert tool.description == "valid description"

    def test_bind_param(self):
        core_tool = MagicMock()
        core_tool.__name__ = "valid_tool"
        core_tool.__doc__ = "valid doc"
        new_core_tool = MagicMock()
        new_core_tool.__name__ = "valid_tool"
        new_core_tool.__doc__ = "valid doc"
        core_tool.bind_params.return_value = new_core_tool

        tool = ToolboxTool(core_tool)
        bound_tool = tool.bind_param("param_a", "val_a")

        core_tool.bind_params.assert_called_once_with({"param_a": "val_a"})
        assert isinstance(bound_tool, ToolboxTool)
        assert bound_tool._core_tool is new_core_tool

    def test_bind_secure_param(self):
        core_tool = MagicMock()
        core_tool.__name__ = "valid_tool"
        core_tool.__doc__ = "valid doc"
        new_core_tool = MagicMock()
        new_core_tool.__name__ = "valid_tool"
        new_core_tool.__doc__ = "valid doc"
        core_tool.bind_secure_params.return_value = new_core_tool

        tool = ToolboxTool(core_tool)
        bound_tool = tool.bind_secure_param("api_key", "secret123")

        core_tool.bind_secure_params.assert_called_once_with({"api_key": "secret123"})
        assert isinstance(bound_tool, ToolboxTool)
        assert bound_tool._core_tool is new_core_tool

    def test_bind_secure_params(self):
        core_tool = MagicMock()
        core_tool.__name__ = "valid_tool"
        core_tool.__doc__ = "valid doc"
        new_core_tool = MagicMock()
        new_core_tool.__name__ = "valid_tool"
        new_core_tool.__doc__ = "valid doc"
        core_tool.bind_secure_params.return_value = new_core_tool

        tool = ToolboxTool(core_tool)
        sec_dict = {"api_key": "secret123", "db_pass": "pass"}
        bound_tool = tool.bind_secure_params(sec_dict)

        core_tool.bind_secure_params.assert_called_once_with(sec_dict)
        assert isinstance(bound_tool, ToolboxTool)
        assert bound_tool._core_tool is new_core_tool
