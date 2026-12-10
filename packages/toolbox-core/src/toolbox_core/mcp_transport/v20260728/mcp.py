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

import time
from typing import Mapping, Optional, TypeVar

from pydantic import BaseModel

from ... import version
from ...exceptions import ProtocolNegotiationError
from ...protocol import ManifestSchema, Protocol, TelemetryAttributes
from .. import telemetry
from ..transport_base import _McpHttpTransportBase
from . import types

ReceiveResultT = TypeVar("ReceiveResultT", bound=BaseModel)


class McpHttpTransportV20260728(_McpHttpTransportBase):
    """Transport for the MCP draft Request-Metadata (v2026-07-28) protocol."""

    async def _send_request(
        self,
        url: str,
        request: types.MCPRequest[ReceiveResultT] | types.MCPNotification,
        headers: Optional[Mapping[str, str]] = None,
    ) -> ReceiveResultT | None:
        """Sends a JSON-RPC request to the MCP server."""
        req_headers = dict(headers or {})
        req_headers["MCP-Protocol-Version"] = self._protocol_version

        # Inject SEP-2243 routing headers
        req_headers["Mcp-Method"] = request.method
        params = getattr(request, "params", None)
        if params is not None:
            if request.method in ("tools/call", "prompts/get"):
                name = getattr(params, "name", None)
                if name is not None:
                    req_headers["Mcp-Name"] = str(name)
            elif request.method == "resources/read":
                uri = getattr(params, "uri", None)
                if uri is not None:
                    req_headers["Mcp-Name"] = str(uri)

        # Dynamically update the _meta protocol version in the parameters model
        if hasattr(request, "params") and request.params is not None:
            if (
                hasattr(request.params, "field_meta")
                and request.params.field_meta is not None
            ):
                request.params.field_meta.protocol_version = self._protocol_version

        params = (
            request.params.model_dump(mode="json", exclude_none=True, by_alias=True)
            if isinstance(request.params, BaseModel)
            else request.params
        )

        rpc_msg: BaseModel
        if isinstance(request, types.MCPNotification):
            rpc_msg = types.JSONRPCNotification(method=request.method, params=params)
        else:
            rpc_msg = types.JSONRPCRequest(method=request.method, params=params)

        payload = rpc_msg.model_dump(mode="json", exclude_none=True)

        async with self._session.post(
            url, json=payload, headers=req_headers, allow_redirects=False
        ) as response:
            self._raise_for_redirect(response)
            json_resp = None
            if not response.ok:
                try:
                    json_resp = await response.json()
                except Exception:
                    # Not JSON, fallback to raw text
                    error_text = await response.text()
                    raise RuntimeError(
                        "API request failed with status"
                        f" {response.status} ({response.reason}). Server response:"
                        f" {error_text}"
                    )
            else:
                if response.status == 204 or response.content.at_eof():
                    return None
                json_resp = await response.json()

            # Check for JSON-RPC Error
            if json_resp and isinstance(json_resp, dict) and "error" in json_resp:
                err_val = json_resp["error"]
                if (
                    isinstance(err_val, dict)
                    and err_val.get("code")
                    == types.UNSUPPORTED_PROTOCOL_VERSION_ERROR_CODE
                ):
                    server_supported = err_val.get("data", {}).get("supported", [])
                    client_supported = (
                        self._supported_protocols
                        or Protocol.get_supported_mcp_versions()
                    )
                    mutually_supported = [
                        v for v in client_supported if v in server_supported
                    ]
                    if mutually_supported:
                        raise ProtocolNegotiationError(mutually_supported[0])
                    else:
                        raise RuntimeError(
                            "No mutually supported protocol version. "
                            f"Client supports: {client_supported}, "
                            f"Server supports: {server_supported}"
                        )
                elif (
                    isinstance(err_val, str)
                    and (
                        "invalid protocol version" in err_val.lower()
                        or "unsupported protocol version" in err_val.lower()
                    )
                ) or (
                    isinstance(err_val, dict)
                    and (
                        "invalid protocol version"
                        in str(err_val.get("message", "")).lower()
                        or "unsupported protocol version"
                        in str(err_val.get("message", "")).lower()
                    )
                ):
                    # Cascading Fallback: Legacy servers throw this string error.
                    # We pick the next version from the user's supported list.
                    client_supported = (
                        self._supported_protocols
                        or Protocol.get_supported_mcp_versions()
                    )
                    try:
                        current_idx = client_supported.index(self._protocol_version)
                        if current_idx + 1 < len(client_supported):
                            raise ProtocolNegotiationError(
                                client_supported[current_idx + 1]
                            )
                        else:
                            raise RuntimeError(
                                "Server threw 'invalid protocol version' but no fallback versions "
                                "remain in the user's supported protocols array."
                            )
                    except ValueError:
                        raise RuntimeError(
                            f"Invalid state: current protocol "
                            f"{self._protocol_version} is not in "
                            f"supported_protocols."
                        )

                try:
                    err = types.JSONRPCError.model_validate(json_resp).error
                except Exception:
                    err = None

                if err:
                    raise RuntimeError(
                        f"MCP request failed with code {err.code}: {err.message}"
                    )
                else:
                    raw_error = json_resp.get("error", {})
                    raise RuntimeError(f"MCP request failed: {raw_error}")

            # If response.ok was False, but there was no JSON-RPC "error" field
            if not response.ok:
                raise RuntimeError(
                    f"API request failed with status {response.status} ({response.reason}). "
                    f"Server response: {json_resp}"
                )

            # Parse Result
            if isinstance(request, types.MCPRequest):
                try:
                    rpc_resp = types.JSONRPCResponse.model_validate(json_resp)
                    return request.get_result_model().model_validate(rpc_resp.result)
                except Exception as e:
                    raise RuntimeError(f"Failed to parse JSON-RPC response: {e}")
            return None

    async def _initialize_session(
        self, headers: Optional[Mapping[str, str]] = None
    ) -> None:
        """No-op for stateless transport since there is no session handshake."""
        pass

    def _request_meta(self) -> types.MCPMeta:
        return types.MCPMeta(
            protocol_version=self._protocol_version,
            client_info=types.Implementation(
                name=self._client_name or "toolbox-core-python",
                version=self._client_version or version.__version__,
            ),
            client_capabilities=types.ClientCapabilities(),
        )

    async def groups_list(
        self, headers: Optional[Mapping[str, str]] = None
    ) -> list[str]:
        await self._ensure_initialized(headers=headers)
        result = await self._send_request(
            url=self.base_url,
            request=types.ListGroupsRequest(
                params=types.ListGroupsRequestParams(field_meta=self._request_meta())
            ),
            headers=headers,
        )
        if result is None:
            raise RuntimeError("Failed to list toolsets: No response from server.")
        return [group.name for group in result.groups]

    async def tools_list(
        self,
        toolset_name: Optional[str] = None,
        headers: Optional[Mapping[str, str]] = None,
    ) -> ManifestSchema:
        """Lists available tools from the server using the MCP protocol."""
        url = self._build_toolset_url(toolset_name)
        await self._ensure_initialized(headers=headers)

        meta = self._request_meta()

        if self._telemetry_enabled:
            operation_start = time.time()
            span, traceparent, tracestate = telemetry.start_span(
                self._tracer,
                "tools/list",
                self._protocol_version,
                url,
                network_transport="tcp",
            )
            if span is not None:
                meta.traceparent = traceparent or None
                meta.tracestate = tracestate or None

        error: Optional[Exception] = None
        try:
            result = await self._send_request(
                url=url,
                request=types.ListToolsRequest(
                    params=types.ListToolsRequestParams(field_meta=meta)
                ),
                headers=headers,
            )
            if result is None:
                raise RuntimeError("Failed to list tools: No response from server.")

            tools_map = {t["name"]: self._convert_tool_schema(t) for t in result.tools}

            if (
                result.field_meta
                and result.field_meta.server_info
                and result.field_meta.server_info.version
            ):
                self._server_version = result.field_meta.server_info.version

            return ManifestSchema(
                serverVersion=self._server_version or "",
                tools=tools_map,
            )

        except Exception as e:
            error = e
            raise
        finally:
            if self._telemetry_enabled:
                operation_duration = time.time() - operation_start
                telemetry.record_operation_duration(
                    self._operation_duration_histogram,
                    operation_duration,
                    "tools/list",
                    self._protocol_version,
                    url,
                    network_transport="tcp",
                    error=error,
                )
                telemetry.end_span(span, error=error)

    async def tool_get(
        self, tool_name: str, headers: Optional[Mapping[str, str]] = None
    ) -> ManifestSchema:
        """Gets a single tool from the server by listing all and filtering."""
        manifest = await self.tools_list(headers=headers)

        if tool_name not in manifest.tools:
            raise ValueError(f"Tool '{tool_name}' not found.")

        return ManifestSchema(
            serverVersion=manifest.serverVersion,
            tools={tool_name: manifest.tools[tool_name]},
        )

    async def tool_invoke(
        self,
        tool_name: str,
        arguments: dict,
        headers: Optional[Mapping[str, str]],
        telemetry_attributes: Optional[TelemetryAttributes] = None,
        secure_arguments: Optional[dict] = None,
    ) -> str:
        """Invokes a specific tool on the server using the MCP protocol."""
        await self._ensure_initialized(headers=headers)

        payload = self._build_telemetry_payload(telemetry_attributes)

        meta = types.MCPMeta(
            protocol_version=self._protocol_version,
            client_info=types.Implementation(
                name=self._client_name or "toolbox-core-python",
                version=self._client_version or version.__version__,
            ),
            client_capabilities=types.ClientCapabilities(),
            telemetry_attributes=payload,
        )

        span = None
        if self._telemetry_enabled:
            operation_start = time.time()
            span, traceparent, tracestate = telemetry.start_span(
                self._tracer,
                "tools/call",
                self._protocol_version,
                self._mcp_base_url,
                tool_name=tool_name,
                network_transport="tcp",
            )
            meta.traceparent = traceparent or None
            meta.tracestate = tracestate or None
            if span is not None and payload:
                for key, value in payload.items():
                    span.set_attribute(key, value)

        error: Optional[Exception] = None
        try:
            result = await self._send_request(
                url=self._mcp_base_url,
                request=types.CallToolRequest(
                    params=types.CallToolRequestParams(
                        name=tool_name,
                        arguments=arguments,
                        secure_arguments=secure_arguments or None,
                        field_meta=meta,
                    )
                ),
                headers=headers,
            )

            if result is None:
                raise RuntimeError(
                    f"Failed to invoke tool '{tool_name}': No response from server."
                )

            return self._process_tool_result_content(result.content)
        except Exception as e:
            error = e
            raise
        finally:
            if self._telemetry_enabled:
                operation_duration = time.time() - operation_start
                telemetry.record_operation_duration(
                    self._operation_duration_histogram,
                    operation_duration,
                    "tools/call",
                    self._protocol_version,
                    self._mcp_base_url,
                    tool_name=tool_name,
                    network_transport="tcp",
                    error=error,
                )
                telemetry.end_span(span, error=error)
