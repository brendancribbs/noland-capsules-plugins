#!/usr/bin/env python3
"""Zero-dependency Python 3.10+ bridge connecting local Ollama to Noland Context Capsules MCP.

Talks directly to:
  - Hosted stateless Streamable HTTP MCP: https://capsules.nolandsoftwarellc.com/mcp
  - Local Ollama chat API:                http://localhost:11434/api/chat

Usage:
  python ollama_bridge.py "Check for traps before I write Stripe webhook code"
  python ollama_bridge.py --model qwen3.5:9b --mode safe "Search capsules for LLM pricing"

Optional environment variables:
  NOLAND_PASS_TOKEN  All Access pass token (ncp_...) sent as X-Pass-Token
  NOLAND_API_KEY     Prepaid credits key (ncc_...) sent as X-Api-Key
  OLLAMA_HOST        Ollama base URL or host:port without http:// (default: http://localhost:11434)
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
import urllib.error
import urllib.request
from typing import Any

DEFAULT_MCP_URL = "https://capsules.nolandsoftwarellc.com/mcp"
DEFAULT_OLLAMA_HOST = "http://localhost:11434"
MCP_PROTOCOL_VERSION = "2025-06-18"

SAFE_TOOLS = frozenset({
    "check_traps",
    "preflight_project",
    "search_capsules",
    "preview_capsule",
    "check_capsule_rows",
})

READONLY_TOOLS = frozenset({
    "search_capsules",
    "preview_capsule",
})

SYSTEM_PROMPT = (
    "You have access to Noland Context Capsules tools for verified reference data and API/library trap checks. "
    "Call check_traps or preflight_project before writing integration code. Inspect valid_until and cite "
    "verified_at and source_url. Never coerce UNKNOWN, NOT_APPLICABLE, or UNVERIFIED cells to 0, free, or allowed. "
    "Never call buy_capsule without explicit user confirmation."
)


class StatelessMcpClient:
    """Minimal stateless Streamable HTTP JSON-RPC 2.0 client for Noland Context Capsules."""

    def __init__(
        self,
        endpoint: str = DEFAULT_MCP_URL,
        *,
        api_key: str | None = None,
        pass_token: str | None = None,
        timeout: float = 20.0,
    ) -> None:
        self.endpoint = endpoint.rstrip("/")
        self.api_key = (api_key or "").strip() or None
        self.pass_token = (pass_token or "").strip() or None
        self.timeout = timeout
        self._id = 0

    def _headers(self) -> dict[str, str]:
        headers = {
            "Content-Type": "application/json",
            "Accept": "application/json",
            "MCP-Protocol-Version": MCP_PROTOCOL_VERSION,
            "User-Agent": "noland-ollama-bridge/0.1.0",
        }
        if self.api_key:
            headers["X-Api-Key"] = self.api_key
        if self.pass_token:
            headers["X-Pass-Token"] = self.pass_token
        return headers

    def rpc(self, method: str, params: dict[str, Any] | None = None) -> Any:
        self._id += 1
        body = json.dumps({
            "jsonrpc": "2.0",
            "id": self._id,
            "method": method,
            **({"params": params} if params is not None else {}),
        }).encode("utf-8")

        for attempt in range(2):
            req = urllib.request.Request(self.endpoint, data=body, headers=self._headers(), method="POST")
            try:
                with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                    data = json.loads(resp.read().decode("utf-8"))
                    if "error" in data:
                        raise RuntimeError(f"MCP error: {data['error'].get('message', data['error'])}")
                    return data.get("result")
            except urllib.error.HTTPError as exc:
                if exc.code == 429 and attempt == 0:
                    retry_after = exc.headers.get("Retry-After")
                    wait = int(float(retry_after)) if retry_after and retry_after.replace(".", "", 1).isdigit() else 2
                    if 0 < wait <= 5:
                        time.sleep(wait)
                        continue
                raise RuntimeError(f"MCP HTTP {exc.code} from {self.endpoint}") from None

    def list_tools(self) -> list[dict[str, Any]]:
        result = self.rpc("tools/list") or {}
        return [t for t in result.get("tools", []) if isinstance(t, dict)]

    def call_tool(self, name: str, arguments: dict[str, Any]) -> str:
        result = self.rpc("tools/call", {"name": name, "arguments": arguments}) or {}
        blocks = result.get("content") or []
        return "\n".join(b.get("text", "") for b in blocks if isinstance(b, dict) and b.get("type") == "text")


def filter_tools(tools: list[dict[str, Any]], *, mode: str, allow_purchase: bool) -> list[dict[str, Any]]:
    allowed: list[dict[str, Any]] = []
    for tool in tools:
        name = tool.get("name", "")
        if name == "buy_capsule" and not allow_purchase:
            continue
        if mode == "readonly" and name not in READONLY_TOOLS:
            continue
        if mode == "safe" and name not in SAFE_TOOLS and not (allow_purchase and name in ("buy_capsule", "report_capsule_outcome")):
            continue
        allowed.append(tool)
    return allowed


def to_ollama_tools(mcp_tools: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return [
        {
            "type": "function",
            "function": {
                "name": t["name"],
                "description": t.get("description", ""),
                "parameters": t.get("inputSchema", {"type": "object", "properties": {}}),
            },
        }
        for t in mcp_tools
    ]


def normalize_ollama_host(ollama_host: str) -> str:
    """Accept an Ollama base URL or a bare host:port."""
    host = ollama_host.strip() or DEFAULT_OLLAMA_HOST
    if not host.lower().startswith(("http://", "https://")):
        host = "http://" + host
    return host.rstrip("/")


def ollama_chat(
    ollama_host: str,
    *,
    model: str,
    messages: list[dict[str, Any]],
    tools: list[dict[str, Any]],
    num_ctx: int = 65536,
    timeout: float = 120.0,
) -> dict[str, Any]:
    url = f"{normalize_ollama_host(ollama_host)}/api/chat"
    payload = {
        "model": model,
        "messages": messages,
        "tools": tools,
        "stream": False,
        "options": {"num_ctx": num_ctx},
    }
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def run_agent(
    prompt: str,
    *,
    model: str = "qwen3.5:9b",
    ollama_host: str = DEFAULT_OLLAMA_HOST,
    mcp_url: str = DEFAULT_MCP_URL,
    mode: str = "safe",
    allow_purchase: bool = False,
    num_ctx: int = 65536,
    max_turns: int = 8,
) -> str:
    ollama_host = normalize_ollama_host(ollama_host)
    mcp = StatelessMcpClient(
        mcp_url,
        api_key=os.environ.get("NOLAND_API_KEY"),
        pass_token=os.environ.get("NOLAND_PASS_TOKEN"),
    )
    raw_tools = mcp.list_tools()
    selected = filter_tools(raw_tools, mode=mode, allow_purchase=allow_purchase)
    ollama_tools = to_ollama_tools(selected)
    allowed_names = {t["name"] for t in selected}

    messages: list[dict[str, Any]] = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": prompt},
    ]

    for _ in range(max_turns):
        resp = ollama_chat(
            ollama_host,
            model=model,
            messages=messages,
            tools=ollama_tools,
            num_ctx=num_ctx,
        )
        msg = resp.get("message") or {}
        messages.append(msg)

        tool_calls = msg.get("tool_calls") or []
        if not tool_calls:
            return str(msg.get("content") or "")

        for call in tool_calls:
            fn = call.get("function") or {}
            name = str(fn.get("name") or "")
            raw_args = fn.get("arguments") or {}
            if isinstance(raw_args, str):
                try:
                    args = json.loads(raw_args)
                except ValueError:
                    args = {}
            else:
                args = raw_args if isinstance(raw_args, dict) else {}

            if name not in allowed_names:
                output = f"Tool '{name}' is not enabled in mode='{mode}'."
            else:
                print(f"[tool] {name}({json.dumps(args)})", file=sys.stderr)
                try:
                    output = mcp.call_tool(name, args)
                except Exception as exc:  # noqa: BLE001
                    output = f"Tool call failed: {exc}"

            messages.append({"role": "tool", "content": output})

    return "Reached max tool-calling turns without a final response."


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run a local Ollama model with Noland Context Capsules MCP tools.")
    parser.add_argument("prompt", help="User prompt to send to the local model.")
    parser.add_argument("--model", default="qwen3.5:9b", help="Ollama model name (must support tools).")
    parser.add_argument("--ollama-host", default=os.environ.get("OLLAMA_HOST", DEFAULT_OLLAMA_HOST))
    parser.add_argument("--mcp-url", default=os.environ.get("NOLAND_MCP_URL", DEFAULT_MCP_URL))
    parser.add_argument("--mode", choices=("safe", "readonly", "full"), default="safe")
    parser.add_argument("--allow-purchase", action="store_true", help="Allow buy_capsule calls (disabled by default).")
    parser.add_argument("--num-ctx", type=int, default=65536, help="Ollama context window tokens.")
    args = parser.parse_args(argv)

    answer = run_agent(
        args.prompt,
        model=args.model,
        ollama_host=args.ollama_host,
        mcp_url=args.mcp_url,
        mode=args.mode,
        allow_purchase=args.allow_purchase,
        num_ctx=args.num_ctx,
    )
    print(answer)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
