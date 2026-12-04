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

import uuid
from typing import Any, Generic, Literal, Type, TypeVar

from pydantic import BaseModel, ConfigDict, Field

UNSUPPORTED_PROTOCOL_VERSION_ERROR_CODE = -32022


class _BaseMCPModel(BaseModel):
    """Base model with common configuration."""

    model_config = ConfigDict(extra="allow")


class JSONRPCRequest(_BaseMCPModel):
    jsonrpc: Literal["2.0"] = "2.0"
    id: str | int = Field(default_factory=lambda: str(uuid.uuid4()))
    method: str
    params: dict[str, Any] | None = None


class JSONRPCNotification(_BaseMCPModel):
    """A notification which does not expect a response (no ID)."""

    jsonrpc: Literal["2.0"] = "2.0"
    method: str
    params: dict[str, Any] | None = None


class JSONRPCResponse(_BaseMCPModel):
    jsonrpc: Literal["2.0"]
    id: str | int
    result: dict[str, Any]


class ErrorData(_BaseMCPModel):
    code: int
    message: str
    data: Any | None = None


class JSONRPCError(_BaseMCPModel):
    jsonrpc: Literal["2.0"]
    id: str | int
    error: ErrorData


class SamplingCapabilities(_BaseMCPModel):
    context: dict[str, Any] | None = None
    tools: dict[str, Any] | None = None


class ElicitationCapabilities(_BaseMCPModel):
    form: dict[str, Any] | None = None
    url: dict[str, Any] | None = None


class ClientCapabilities(_BaseMCPModel):
    experimental: dict[str, Any] | None = None
    roots: dict[str, Any] | None = None
    sampling: SamplingCapabilities | None = None
    elicitation: ElicitationCapabilities | None = None
    extensions: dict[str, Any] | None = Field(
        default_factory=lambda: {"com.google.cloud/toolbox.v1": {}}
    )


class Implementation(_BaseMCPModel):
    name: str
    version: str


class MCPMeta(_BaseMCPModel):
    """Metadata for MCP requests.

    Carries the three required fields in io.modelcontextprotocol/* namespace.
    """

    protocol_version: str = Field(
        ..., serialization_alias="io.modelcontextprotocol/protocolVersion"
    )
    client_info: Implementation = Field(
        ..., serialization_alias="io.modelcontextprotocol/clientInfo"
    )
    client_capabilities: ClientCapabilities = Field(
        ..., serialization_alias="io.modelcontextprotocol/clientCapabilities"
    )

    # Tracing and attributes
    traceparent: str | None = None
    tracestate: str | None = None
    telemetry_attributes: dict[str, Any] | None = Field(
        default=None, serialization_alias="dev.mcp-toolbox/telemetry"
    )


class MCPResultMeta(_BaseMCPModel):
    """Metadata carried in _meta block for responses."""

    server_info: Implementation | None = Field(
        default=None, alias="io.modelcontextprotocol/serverInfo"
    )


class MCPResult(_BaseMCPModel):
    """Base model for all MCP results in draft specification."""

    result_type: str = Field(default="complete", alias="resultType")
    field_meta: MCPResultMeta | None = Field(default=None, alias="_meta")


class ListToolsResult(MCPResult):
    tools: list[dict[str, Any]]


class Group(_BaseMCPModel):
    name: str


class ListGroupsResult(MCPResult):
    groups: list[Group]


class TextContent(_BaseMCPModel):
    type: Literal["text"]
    text: str


class CallToolResult(MCPResult):
    content: list[TextContent]
    isError: bool = False


ResultT = TypeVar("ResultT", bound=BaseModel)


class MCPRequest(_BaseMCPModel, Generic[ResultT]):
    method: str
    params: dict[str, Any] | BaseModel | None = None

    def get_result_model(self) -> Type[ResultT]:
        raise NotImplementedError


class MCPNotification(_BaseMCPModel):
    method: str
    params: dict[str, Any] | BaseModel | None = None


class ListToolsRequestParams(_BaseMCPModel):
    field_meta: MCPMeta = Field(..., serialization_alias="_meta")


class ListToolsRequest(MCPRequest[ListToolsResult]):
    method: Literal["tools/list"] = "tools/list"
    params: ListToolsRequestParams

    def get_result_model(self) -> Type[ListToolsResult]:
        return ListToolsResult


class ListGroupsRequestParams(_BaseMCPModel):
    field_meta: MCPMeta = Field(..., serialization_alias="_meta")


class ListGroupsRequest(MCPRequest[ListGroupsResult]):
    method: Literal["groups/list"] = "groups/list"
    params: ListGroupsRequestParams

    def get_result_model(self) -> Type[ListGroupsResult]:
        return ListGroupsResult


class CallToolRequestParams(_BaseMCPModel):
    name: str
    arguments: dict[str, Any]
    secure_arguments: dict[str, Any] | None = Field(
        default=None, serialization_alias="secureArguments"
    )
    field_meta: MCPMeta = Field(..., serialization_alias="_meta")


class CallToolRequest(MCPRequest[CallToolResult]):
    method: Literal["tools/call"] = "tools/call"
    params: CallToolRequestParams

    def get_result_model(self) -> Type[CallToolResult]:
        return CallToolResult
