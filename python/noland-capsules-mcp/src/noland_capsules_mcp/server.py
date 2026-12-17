"""Local stdio JSON-RPC 2.0 MCP server bridging to Noland Context Capsules."""

from __future__ import annotations

import json
import sys
from typing import Any, TextIO

from . import DEFAULT_ENDPOINT, SERVER_NAME, SUPPORTED_PROTOCOLS, __version__
from .cache import DiskCache, auth_fingerprint
from .upstream import UpstreamError, UpstreamMcpClient, redact_secrets
from .verifier import VERIFY_LOCAL_CAPSULE_TOOL, verify_local_capsule

VALID_MODES = ("safe", "readonly", "full")

SAFE_UPSTREAM_TOOLS: frozenset[str] = frozenset({
    "check_traps",
    "preflight_project",
    "search_capsules",
    "preview_capsule",
    "check_capsule_rows",
})

READONLY_UPSTREAM_TOOLS: frozenset[str] = frozenset({
    "search_capsules",
    "preview_capsule",
})


def text_result(value: Any, *, is_error: bool = False) -> dict[str, Any]:
    text = value if isinstance(value, str) else json.dumps(value, indent=2)
    result: dict[str, Any] = {"content": [{"type": "text", "text": text}]}
    if is_error:
        result["isError"] = True
    return result


def _cache_key_for_call(tool_name: str, arguments: dict[str, Any]) -> dict[str, Any]:
    """Normalize tool arguments for cache keying without exposing secrets."""
    cleaned = {k: v for k, v in arguments.items() if k != "api_key"}
    if tool_name in ("check_traps", "preflight_project") and isinstance(cleaned.get("stack"), list):
        cleaned["stack"] = sorted(str(item).strip().lower() for item in cleaned["stack"])
    if isinstance(cleaned.get("intent"), str):
        cleaned["intent"] = " ".join(cleaned["intent"].strip().split())
    return cleaned


class LocalMcpServer:
    """MCP stdio bridge with tool filtering, freshness-aware caching, and local ZIP verification."""

    def __init__(
        self,
        upstream: UpstreamMcpClient,
        *,
        cache: DiskCache | None = None,
        mode: str = "safe",
        allow_purchase: bool = False,
        offline: bool = False,
    ) -> None:
        if mode not in VALID_MODES:
            raise ValueError(f"Unsupported mode {mode!r}; expected one of {', '.join(VALID_MODES)}")
        self.upstream = upstream
        self.cache = cache if cache is not None else DiskCache()
        self.mode = mode
        self.allow_purchase = allow_purchase
        self.offline = offline

    def _instructions(self) -> str:
        auth_note = (
            "Credentials from NOLAND_API_KEY / NOLAND_PASS_TOKEN are injected automatically as HTTP headers; "
            "never echo or invent API keys in tool arguments."
            if (self.upstream.api_key or self.upstream.pass_token)
            else "Running anonymously (free catalog search, previews, preflight_project, and free Anthropic trap pack)."
        )
        purchase_note = (
            "Purchasing (buy_capsule) is enabled; never call buy_capsule without explicit user confirmation."
            if self.allow_purchase
            else "Purchasing (buy_capsule) is disabled in this local session for safety."
        )
        return (
            f"Noland Context Capsules local MCP bridge (mode={self.mode}). "
            "Call check_traps or preflight_project before writing integration code, inspect valid_until and "
            "verified_at on capsules, never coerce UNKNOWN/NOT_APPLICABLE/UNVERIFIED cells to 0/free/allowed, "
            "and use verify_local_capsule before reading downloaded .zip archives. "
            f"{auth_note} {purchase_note}"
        )

    def _is_upstream_tool_allowed(self, name: str) -> bool:
        if name == "buy_capsule":
            return self.allow_purchase and self.mode in ("safe", "full")
        if self.mode == "readonly":
            return name in READONLY_UPSTREAM_TOOLS
        if self.mode == "safe":
            if name in SAFE_UPSTREAM_TOOLS:
                return True
            if self.allow_purchase and name == "report_capsule_outcome":
                return True
            return False
        # mode == "full"
        return True

    def _fetch_upstream_tools(self) -> list[dict[str, Any]]:
        auth_id = auth_fingerprint(self.upstream.api_key, self.upstream.pass_token)
        cached = self.cache.get(
            self.upstream.endpoint,
            "tools/list",
            {"v": 1},
            auth_id=auth_id,
            allow_stale_ttl=self.offline,
        )
        if self.offline:
            return cached if isinstance(cached, list) else []

        if isinstance(cached, list):
            return cached

        try:
            tools = self.upstream.list_tools()
            self.cache.set(self.upstream.endpoint, "tools/list", {"v": 1}, tools, auth_id=auth_id)
            return tools
        except UpstreamError as exc:
            # Fall back to stale cached tool definitions if upstream is temporarily unreachable.
            stale = self.cache.get(
                self.upstream.endpoint,
                "tools/list",
                {"v": 1},
                auth_id=auth_id,
                allow_stale_ttl=True,
            )
            if isinstance(stale, list):
                print(f"[noland-capsules-mcp] upstream unreachable, using cached tool list: {exc}", file=sys.stderr)
                return stale
            print(f"[noland-capsules-mcp] failed to load upstream tools: {exc}", file=sys.stderr)
            return []

    def list_tools(self) -> list[dict[str, Any]]:
        upstream_tools = self._fetch_upstream_tools()
        filtered = [
            tool for tool in upstream_tools
            if isinstance(tool.get("name"), str) and self._is_upstream_tool_allowed(tool["name"])
        ]
        # Always include local SHA-256 / manifest / valid_until verifier.
        filtered.append(VERIFY_LOCAL_CAPSULE_TOOL)
        return filtered

    def list_prompts(self) -> list[dict[str, Any]]:
        auth_id = auth_fingerprint(self.upstream.api_key, self.upstream.pass_token)
        cached = self.cache.get(
            self.upstream.endpoint,
            "prompts/list",
            {"v": 1},
            auth_id=auth_id,
            allow_stale_ttl=self.offline,
        )
        if self.offline:
            return cached if isinstance(cached, list) else []

        if isinstance(cached, list):
            return cached

        try:
            prompts = self.upstream.list_prompts()
            self.cache.set(self.upstream.endpoint, "prompts/list", {"v": 1}, prompts, auth_id=auth_id)
            return prompts
        except UpstreamError as exc:
            stale = self.cache.get(
                self.upstream.endpoint,
                "prompts/list",
                {"v": 1},
                auth_id=auth_id,
                allow_stale_ttl=True,
            )
            if isinstance(stale, list):
                print(f"[noland-capsules-mcp] upstream unreachable, using cached prompts list: {exc}", file=sys.stderr)
                return stale
            if exc.rpc_code == -32601:
                return []
            print(f"[noland-capsules-mcp] failed to load upstream prompts: {exc}", file=sys.stderr)
            return []

    def get_prompt(self, name: str, arguments: dict[str, Any] | None = None) -> dict[str, Any]:
        if self.offline:
            raise UpstreamError(
                "Offline mode is enabled; prompts/get requires the hosted MCP server.",
                rpc_code=-32000,
            )
        return self.upstream.get_prompt(name, arguments)

    def call_tool(self, name: str, arguments: dict[str, Any]) -> dict[str, Any]:
        if name == VERIFY_LOCAL_CAPSULE_TOOL["name"]:
            zip_path = arguments.get("zip_path")
            if not isinstance(zip_path, str) or not zip_path.strip():
                return text_result("zip_path is required and must be a non-empty string.", is_error=True)
            expected_sha = arguments.get("expected_sha256")
            if expected_sha is not None and not isinstance(expected_sha, str):
                return text_result("expected_sha256 must be a 64-character hex string.", is_error=True)
            report = verify_local_capsule(zip_path, expected_sha256=expected_sha)
            return text_result(report, is_error=not report.get("ok", False))

        if not self._is_upstream_tool_allowed(name):
            if name == "buy_capsule":
                return text_result(
                    "buy_capsule is disabled by default in local AI sessions to prevent accidental orders. "
                    "Re-launch noland-capsules-mcp with --allow-purchase (or NOLAND_ALLOW_PURCHASE=1) if you want "
                    "to create Stripe Checkout links or spend prepaid credits.",
                    is_error=True,
                )
            return text_result(
                f"Tool '{name}' is disabled in mode='{self.mode}'. "
                "Re-launch noland-capsules-mcp with --mode full if you need write/reporting tools.",
                is_error=True,
            )

        effective_api_key = arguments.get("api_key") if isinstance(arguments.get("api_key"), str) else self.upstream.api_key
        auth_id = auth_fingerprint(effective_api_key, self.upstream.pass_token)
        cache_key = _cache_key_for_call(name, arguments)

        cached = self.cache.get(
            self.upstream.endpoint,
            name,
            cache_key,
            auth_id=auth_id,
            allow_stale_ttl=self.offline,
        )
        if isinstance(cached, dict):
            return cached

        if self.offline:
            return text_result(
                f"Offline mode is enabled and no fresh cached response exists for '{name}'. "
                "Disable --offline to fetch from the live Noland Context Capsules MCP server.",
                is_error=True,
            )

        try:
            result = self.upstream.call_tool(name, arguments)
        except UpstreamError as exc:
            # If upstream is unreachable and we have a non-valid_until-expired stale cache hit, use it for read tools.
            stale = self.cache.get(
                self.upstream.endpoint,
                name,
                cache_key,
                auth_id=auth_id,
                allow_stale_ttl=True,
            )
            if isinstance(stale, dict) and exc.status_code is None:
                print(f"[noland-capsules-mcp] upstream error, serving cached '{name}': {exc}", file=sys.stderr)
                return stale
            safe_msg = redact_secrets(
                str(exc),
                tuple(s for s in (effective_api_key, self.upstream.pass_token) if s),
            )
            return text_result(safe_msg, is_error=True)

        self.cache.set(self.upstream.endpoint, name, cache_key, result, auth_id=auth_id)
        return result

    def handle(self, msg: Any) -> dict[str, Any] | None:
        """Handle one JSON-RPC 2.0 message. Returns None for notifications."""
        if not isinstance(msg, dict) or msg.get("jsonrpc") != "2.0" or not isinstance(msg.get("method"), str):
            return {"jsonrpc": "2.0", "id": None, "error": {"code": -32600, "message": "Invalid Request"}}

        req_id = msg.get("id")
        is_notification = "id" not in msg
        method = msg["method"]
        params = msg.get("params") if isinstance(msg.get("params"), dict) else {}

        def reply(result: Any) -> dict[str, Any]:
            return {"jsonrpc": "2.0", "id": req_id, "result": result}

        def error(code: int, message: str) -> dict[str, Any]:
            return {"jsonrpc": "2.0", "id": req_id, "error": {"code": code, "message": message}}

        if method == "initialize":
            asked = params.get("protocolVersion")
            negotiated = asked if isinstance(asked, str) and asked in SUPPORTED_PROTOCOLS else SUPPORTED_PROTOCOLS[0]
            return reply({
                "protocolVersion": negotiated,
                "capabilities": {
                    "tools": {"listChanged": False},
                    "prompts": {"listChanged": False},
                },
                "serverInfo": {"name": SERVER_NAME, "version": __version__},
                "instructions": self._instructions(),
            })

        if method == "ping":
            return reply({})

        if method == "tools/list":
            return reply({"tools": self.list_tools()})

        if method == "tools/call":
            tool_name = params.get("name")
            if not isinstance(tool_name, str) or not tool_name:
                return error(-32602, "Missing tool name")
            tool_args = params.get("arguments")
            if tool_args is None:
                tool_args = {}
            if not isinstance(tool_args, dict):
                return error(-32602, "Tool arguments must be an object")
            return reply(self.call_tool(tool_name, tool_args))

        if method == "prompts/list":
            return reply({"prompts": self.list_prompts()})

        if method == "prompts/get":
            prompt_name = params.get("name")
            if not isinstance(prompt_name, str) or not prompt_name:
                return error(-32602, "Missing prompt name")
            prompt_args = params.get("arguments")
            if prompt_args is not None and not isinstance(prompt_args, dict):
                return error(-32602, "Prompt arguments must be an object")
            try:
                return reply(self.get_prompt(prompt_name, prompt_args))
            except UpstreamError as exc:
                safe_msg = redact_secrets(
                    str(exc),
                    tuple(s for s in (self.upstream.api_key, self.upstream.pass_token) if s),
                )
                return error(exc.rpc_code if isinstance(exc.rpc_code, int) else -32000, safe_msg)

        if is_notification or method.startswith("notifications/"):
            return None

        return error(-32601, f"Method not found: {method}")

    def run_stdio(self, stdin: TextIO | None = None, stdout: TextIO | None = None) -> int:
        in_stream = stdin or sys.stdin
        out_stream = stdout or sys.stdout

        for raw_line in in_stream:
            line = raw_line.strip()
            if not line:
                continue
            try:
                msg = json.loads(line)
            except ValueError:
                out_stream.write(json.dumps({
                    "jsonrpc": "2.0",
                    "id": None,
                    "error": {"code": -32700, "message": "Parse error"},
                }) + "\n")
                out_stream.flush()
                continue

            response = self.handle(msg)
            if response is not None:
                out_stream.write(json.dumps(response, separators=(",", ":")) + "\n")
                out_stream.flush()
        return 0
