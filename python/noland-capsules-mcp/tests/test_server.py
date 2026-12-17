"""Integration tests for UpstreamMcpClient + LocalMcpServer with a mock Streamable HTTP transport."""

from __future__ import annotations

import io
import json
import tempfile
import unittest
import urllib.error
from pathlib import Path
from typing import Any

from noland_capsules_mcp import DEFAULT_ENDPOINT
from noland_capsules_mcp.cache import DiskCache
from noland_capsules_mcp.cli import run_check
from noland_capsules_mcp.server import LocalMcpServer
from noland_capsules_mcp.upstream import UpstreamMcpClient

MOCK_TOOLS: list[dict[str, Any]] = [
    {"name": "search_capsules", "description": "Search", "inputSchema": {"type": "object"}},
    {"name": "preview_capsule", "description": "Preview", "inputSchema": {"type": "object"}},
    {"name": "buy_capsule", "description": "Buy", "inputSchema": {"type": "object"}},
    {"name": "report_capsule_outcome", "description": "Report", "inputSchema": {"type": "object"}},
    {"name": "check_capsule_rows", "description": "Check rows", "inputSchema": {"type": "object"}},
    {"name": "request_capsule", "description": "Request", "inputSchema": {"type": "object"}},
    {"name": "check_traps", "description": "Check traps", "inputSchema": {"type": "object"}},
    {"name": "report_hallucination", "description": "Report trap", "inputSchema": {"type": "object"}},
    {"name": "preflight_project", "description": "Preflight", "inputSchema": {"type": "object"}},
]

MOCK_PROMPTS: list[dict[str, Any]] = [
    {
        "name": "preflight-stack",
        "title": "Preflight stack & integrations before coding",
        "description": "Call preflight_project before editing code.",
        "arguments": [{"name": "task", "description": "Task", "required": True}],
    },
    {
        "name": "verify-integration",
        "title": "Verify integration code against wiring invariants & traps",
        "description": "Audit integration code.",
        "arguments": [{"name": "stack", "description": "Packages", "required": False}],
    },
    {
        "name": "lookup-verified-data",
        "title": "Look up verified pricing, quotas, or browser compatibility",
        "description": "Search and preview dated capsules.",
        "arguments": [{"name": "topic", "description": "Topic", "required": True}],
    },
]


class _MockTransport:
    def __init__(self) -> None:
        self.calls: list[dict[str, Any]] = []
        self.headers_seen: list[dict[str, str]] = []
        self.fail_first_429 = False
        self.reject_401 = False
        self.network_down = False

    def __call__(
        self,
        url: str,
        headers: dict[str, str],
        body: bytes,
        timeout: float,
    ) -> tuple[int, dict[str, str], str]:
        if self.network_down:
            raise urllib.error.URLError("network unreachable")

        parsed = json.loads(body.decode("utf-8"))
        lower_headers = {k.lower(): v for k, v in headers.items()}
        self.headers_seen.append(lower_headers)
        self.calls.append(parsed)

        if self.reject_401:
            return 401, {"content-type": "application/json"}, json.dumps({"error": "invalid_api_key"})

        if self.fail_first_429:
            self.fail_first_429 = False
            return (
                429,
                {"content-type": "application/json", "retry-after": "1"},
                json.dumps({"error": "rate limit exceeded"}),
            )

        method = parsed.get("method")
        req_id = parsed.get("id")
        if method == "initialize":
            result: Any = {
                "protocolVersion": "2025-06-18",
                "capabilities": {"tools": {}},
                "serverInfo": {"name": "noland-context-capsules", "version": "0.2.0"},
            }
        elif method == "tools/list":
            result = {"tools": MOCK_TOOLS}
        elif method == "prompts/list":
            result = {"prompts": MOCK_PROMPTS}
        elif method == "prompts/get":
            params = parsed.get("params") or {}
            pname = params.get("name")
            pargs = params.get("arguments") or {}
            if pname not in {p["name"] for p in MOCK_PROMPTS}:
                return (
                    200,
                    {"content-type": "application/json"},
                    json.dumps({"jsonrpc": "2.0", "id": req_id, "error": {"code": -32602, "message": f"Unknown prompt: {pname}"}}),
                )
            result = {
                "description": f"Prompt {pname}",
                "messages": [{"role": "user", "content": {"type": "text", "text": f"{pname}:{json.dumps(pargs, sort_keys=True)}"}}],
            }
        elif method == "tools/call":
            params = parsed.get("params") or {}
            tool_name = params.get("name")
            tool_args = params.get("arguments") or {}
            if tool_name == "preview_capsule":
                payload = {"id": tool_args.get("id"), "valid_until": "2028-01-01", "verified_at": "2026-12-16"}
            elif tool_name == "check_traps":
                has_pass = bool(lower_headers.get("x-pass-token"))
                has_key = bool(lower_headers.get("x-api-key"))
                payload = {"tier": "all_access" if has_pass else ("api_key" if has_key else "anonymous"), "traps": []}
            else:
                payload = {"called": tool_name, "args": tool_args}
            result = {"content": [{"type": "text", "text": json.dumps(payload)}]}
        else:
            result = {}

        return 200, {"content-type": "application/json"}, json.dumps({"jsonrpc": "2.0", "id": req_id, "result": result})


class TestLocalMcpServer(unittest.TestCase):
    def setUp(self) -> None:
        self.transport = _MockTransport()
        self.endpoint = DEFAULT_ENDPOINT
        self.tmp = tempfile.TemporaryDirectory()
        self.cache = DiskCache(cache_dir=Path(self.tmp.name))

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_safe_mode_filters_tools_and_blocks_buy_capsule(self) -> None:
        client = UpstreamMcpClient(self.endpoint, transport=self.transport)
        server = LocalMcpServer(client, cache=self.cache, mode="safe", allow_purchase=False)

        tools = server.list_tools()
        names = [t["name"] for t in tools]
        self.assertEqual(
            set(names),
            {
                "check_traps",
                "preflight_project",
                "search_capsules",
                "preview_capsule",
                "check_capsule_rows",
                "verify_local_capsule",
            },
        )
        self.assertNotIn("buy_capsule", names)

        blocked = server.call_tool("buy_capsule", {"id": "stripe"})
        self.assertTrue(blocked.get("isError"))
        self.assertIn("--allow-purchase", blocked["content"][0]["text"])

    def test_allow_purchase_and_full_mode(self) -> None:
        client = UpstreamMcpClient(self.endpoint, transport=self.transport)
        server = LocalMcpServer(client, cache=self.cache, mode="full", allow_purchase=True)
        names = {t["name"] for t in server.list_tools()}
        self.assertIn("buy_capsule", names)
        self.assertIn("report_hallucination", names)
        self.assertIn("verify_local_capsule", names)

    def test_headers_injected_and_cached_calls_avoid_repeat_network_hits(self) -> None:
        secret_key = "ncc_live_" + "b" * 64
        secret_pass = "ncp_" + "c" * 40
        client = UpstreamMcpClient(self.endpoint, api_key=secret_key, pass_token=secret_pass, transport=self.transport)
        server = LocalMcpServer(client, cache=self.cache, mode="safe")

        r1 = server.call_tool("check_traps", {"stack": ["Stripe", "FastAPI"], "intent": "webhooks"})
        r2 = server.call_tool("check_traps", {"stack": ["fastapi", "stripe"], "intent": "webhooks"})
        self.assertEqual(r1, r2)
        tool_calls = [c for c in self.transport.calls if c.get("method") == "tools/call"]
        self.assertEqual(len(tool_calls), 1)
        self.assertEqual(self.transport.headers_seen[0].get("x-api-key"), secret_key)
        self.assertEqual(self.transport.headers_seen[0].get("x-pass-token"), secret_pass)
        self.assertEqual(self.transport.headers_seen[0].get("mcp-protocol-version"), "2025-06-18")
        self.assertEqual(json.loads(r1["content"][0]["text"])["tier"], "all_access")

    def test_429_retry_after_retries_once(self) -> None:
        self.transport.fail_first_429 = True
        client = UpstreamMcpClient(self.endpoint, max_retry_wait=2.0, transport=self.transport)
        server = LocalMcpServer(client, cache=self.cache, mode="safe")
        res = server.call_tool("preview_capsule", {"id": "stripe"})
        self.assertFalse(res.get("isError", False))
        self.assertEqual(len(self.transport.calls), 2)

    def test_401_does_not_leak_secret_key(self) -> None:
        self.transport.reject_401 = True
        secret_key = "ncc_live_" + "d" * 64
        client = UpstreamMcpClient(self.endpoint, api_key=secret_key, transport=self.transport)
        server = LocalMcpServer(client, cache=self.cache, mode="safe")
        res = server.call_tool("check_traps", {"stack": ["stripe"]})
        self.assertTrue(res.get("isError"))
        self.assertNotIn(secret_key, res["content"][0]["text"])

    def test_offline_fallback_serves_cached_tools_and_preview(self) -> None:
        client = UpstreamMcpClient(self.endpoint, transport=self.transport)
        server = LocalMcpServer(client, cache=self.cache, mode="safe")
        # Warm cache while online
        tools_online = server.list_tools()
        preview_online = server.call_tool("preview_capsule", {"id": "stripe"})
        self.assertFalse(preview_online.get("isError", False))

        # Switch to offline mode -> zero additional network calls
        self.transport.network_down = True
        offline_server = LocalMcpServer(client, cache=self.cache, mode="safe", offline=True)
        self.assertEqual(len(offline_server.list_tools()), len(tools_online))
        self.assertEqual(offline_server.call_tool("preview_capsule", {"id": "stripe"}), preview_online)

    def test_run_check_report_never_exposes_secrets(self) -> None:
        secret_key = "ncc_live_" + "e" * 64
        client = UpstreamMcpClient(self.endpoint, api_key=secret_key, transport=self.transport)
        server = LocalMcpServer(client, cache=self.cache, mode="safe")
        buf = io.StringIO()
        rc = run_check(server, out=buf)
        self.assertEqual(rc, 0)
        text = buf.getvalue()
        self.assertNotIn(secret_key, text)
        report = json.loads(text)
        self.assertTrue(report["ok"])
        self.assertTrue(report["auth_configured"]["api_key"])
        self.assertFalse(report["auth_configured"]["pass_token"])
        self.assertEqual(report["exposed_tool_count"], 6)

    def test_stdio_jsonrpc_loop_handles_handshake_and_notifications(self) -> None:
        client = UpstreamMcpClient(self.endpoint, transport=self.transport)
        server = LocalMcpServer(client, cache=self.cache, mode="readonly")
        stdin = io.StringIO(
            json.dumps({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2025-06-18"}}) + "\n"
            + json.dumps({"jsonrpc": "2.0", "method": "notifications/initialized"}) + "\n"
            + json.dumps({"jsonrpc": "2.0", "id": 2, "method": "tools/list"}) + "\n"
            + json.dumps({"jsonrpc": "2.0", "id": 3, "method": "ping"}) + "\n"
        )
        stdout = io.StringIO()
        code = server.run_stdio(stdin=stdin, stdout=stdout)
        self.assertEqual(code, 0)
        lines = [json.loads(line) for line in stdout.getvalue().strip().splitlines()]
        self.assertEqual([m["id"] for m in lines], [1, 2, 3])
        self.assertEqual(lines[0]["result"]["protocolVersion"], "2025-06-18")
        self.assertEqual(lines[0]["result"]["capabilities"]["prompts"], {"listChanged": False})
        tool_names = [t["name"] for t in lines[1]["result"]["tools"]]
        self.assertEqual(set(tool_names), {"search_capsules", "preview_capsule", "verify_local_capsule"})

    def test_prompts_list_and_prompts_get_passthrough(self) -> None:
        client = UpstreamMcpClient(self.endpoint, transport=self.transport)
        server = LocalMcpServer(client, cache=self.cache, mode="safe")

        list_resp = server.handle({"jsonrpc": "2.0", "id": 10, "method": "prompts/list"})
        assert list_resp is not None
        prompts = list_resp["result"]["prompts"]
        self.assertEqual(
            [p["name"] for p in prompts],
            ["preflight-stack", "verify-integration", "lookup-verified-data"],
        )

        # Second prompts/list hits disk cache (only 1 upstream prompts/list call)
        list_resp_2 = server.handle({"jsonrpc": "2.0", "id": 11, "method": "prompts/list"})
        self.assertEqual(list_resp_2["result"], list_resp["result"])
        prompt_list_calls = [c for c in self.transport.calls if c.get("method") == "prompts/list"]
        self.assertEqual(len(prompt_list_calls), 1)

        # prompts/get passes name + arguments through to hosted /mcp
        get_resp = server.handle({
            "jsonrpc": "2.0",
            "id": 12,
            "method": "prompts/get",
            "params": {"name": "preflight-stack", "arguments": {"task": "Stripe webhooks", "stack": "next@15.5, stripe@17.7"}},
        })
        assert get_resp is not None
        self.assertEqual(get_resp["result"]["description"], "Prompt preflight-stack")
        msg_text = get_resp["result"]["messages"][0]["content"]["text"]
        self.assertIn("Stripe webhooks", msg_text)
        self.assertIn("next@15.5, stripe@17.7", msg_text)

        # Unknown prompt forwards upstream -32602 error
        bad_resp = server.handle({
            "jsonrpc": "2.0",
            "id": 13,
            "method": "prompts/get",
            "params": {"name": "does-not-exist"},
        })
        assert bad_resp is not None
        self.assertEqual(bad_resp["error"]["code"], -32602)
        self.assertIn("Unknown prompt", bad_resp["error"]["message"])

        # Missing prompt name rejected locally with -32602
        missing_resp = server.handle({"jsonrpc": "2.0", "id": 14, "method": "prompts/get", "params": {}})
        assert missing_resp is not None
        self.assertEqual(missing_resp["error"]["code"], -32602)

        # Offline mode serves cached prompts/list and rejects prompts/get cleanly
        self.transport.network_down = True
        offline_server = LocalMcpServer(client, cache=self.cache, mode="safe", offline=True)
        off_list = offline_server.handle({"jsonrpc": "2.0", "id": 15, "method": "prompts/list"})
        assert off_list is not None
        self.assertEqual(len(off_list["result"]["prompts"]), 3)
        off_get = offline_server.handle({
            "jsonrpc": "2.0",
            "id": 16,
            "method": "prompts/get",
            "params": {"name": "preflight-stack"},
        })
        assert off_get is not None
        self.assertEqual(off_get["error"]["code"], -32000)
        self.assertIn("Offline mode", off_get["error"]["message"])


if __name__ == "__main__":
    unittest.main()
