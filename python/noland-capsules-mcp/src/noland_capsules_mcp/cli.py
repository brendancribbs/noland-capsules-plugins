"""CLI entrypoint for `noland-capsules-mcp`."""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path
from typing import Any

from . import DEFAULT_ENDPOINT, READONLY_ENDPOINT, __version__
from .cache import DiskCache, default_cache_dir
from .server import VALID_MODES, LocalMcpServer
from .upstream import UpstreamError, UpstreamMcpClient


def _env_flag(name: str) -> bool:
    return os.environ.get(name, "").strip().lower() in ("1", "true", "yes", "on")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="noland-capsules-mcp",
        description=(
            "Local stdio MCP bridge, freshness-aware disk cache, and ZIP verifier "
            "for Noland Context Capsules (https://capsules.nolandsoftwarellc.com)."
        ),
    )
    parser.add_argument(
        "--endpoint",
        default=os.environ.get("NOLAND_MCP_URL", DEFAULT_ENDPOINT),
        help=f"Upstream Streamable HTTP MCP endpoint (default: {DEFAULT_ENDPOINT}).",
    )
    parser.add_argument(
        "--mode",
        choices=VALID_MODES,
        default=os.environ.get("NOLAND_MODE", "safe").strip().lower() or "safe",
        help="Tool exposure mode: 'safe' (default, 6 tools for local models), 'readonly' (3 tools), or 'full'.",
    )
    parser.add_argument(
        "--allow-purchase",
        action="store_true",
        default=_env_flag("NOLAND_ALLOW_PURCHASE"),
        help="Enable buy_capsule (disabled by default to protect local models from accidental orders).",
    )
    parser.add_argument(
        "--cache-dir",
        default=str(default_cache_dir()),
        help="Local disk cache directory (env: NOLAND_CACHE_DIR).",
    )
    parser.add_argument(
        "--no-cache",
        action="store_true",
        default=_env_flag("NOLAND_NO_CACHE"),
        help="Disable local disk caching (env: NOLAND_NO_CACHE=1).",
    )
    parser.add_argument(
        "--offline",
        action="store_true",
        default=_env_flag("NOLAND_OFFLINE"),
        help="Serve only cached results and local zip verification without network calls (env: NOLAND_OFFLINE=1).",
    )
    parser.add_argument(
        "--timeout",
        type=float,
        default=float(os.environ.get("NOLAND_TIMEOUT", "15.0")),
        help="Upstream HTTP timeout in seconds (default: 15.0).",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Test connectivity against the upstream MCP server, print exposed tools, and exit.",
    )
    parser.add_argument(
        "--clear-cache",
        action="store_true",
        help="Remove all cached files in cache-dir and exit.",
    )
    parser.add_argument(
        "--print-config",
        choices=("ollmcp", "lmstudio", "generic", "mcp-remote", "mcp-remote-readonly"),
        help="Print a ready-to-paste MCP client JSON configuration snippet and exit.",
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"%(prog)s {__version__}",
    )
    return parser


def render_config(target: str, *, endpoint: str, mode: str, allow_purchase: bool) -> dict[str, Any]:
    if target == "mcp-remote":
        return {
            "mcpServers": {
                "noland-context-capsules": {
                    "command": "npx",
                    "args": ["-y", "mcp-remote", endpoint],
                }
            }
        }
    if target == "mcp-remote-readonly":
        return {
            "mcpServers": {
                "noland-context-capsules": {
                    "command": "npx",
                    "args": ["-y", "mcp-remote", READONLY_ENDPOINT],
                }
            }
        }

    args = ["noland-capsules-mcp"]
    if mode != "safe":
        args.extend(["--mode", mode])
    if allow_purchase:
        args.append("--allow-purchase")
    if endpoint != DEFAULT_ENDPOINT:
        args.extend(["--endpoint", endpoint])

    return {
        "mcpServers": {
            "noland-context-capsules": {
                "command": "uvx",
                "args": args,
            }
        }
    }


def run_check(server: LocalMcpServer, out: Any = None) -> int:
    stream = out or sys.stdout
    try:
        init = server.upstream.initialize()
        tools = server.list_tools()
        prompts = server.list_prompts()
    except UpstreamError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    server_info = init.get("serverInfo") if isinstance(init, dict) else {}
    report = {
        "ok": True,
        "client_version": __version__,
        "endpoint": server.upstream.endpoint,
        "upstream_server": server_info,
        "protocol_version": init.get("protocolVersion") if isinstance(init, dict) else None,
        "mode": server.mode,
        "allow_purchase": server.allow_purchase,
        "cache_enabled": server.cache.enabled,
        "cache_dir": str(server.cache.cache_dir),
        "auth_configured": {
            "api_key": bool(server.upstream.api_key),
            "pass_token": bool(server.upstream.pass_token),
        },
        "exposed_tool_count": len(tools),
        "exposed_tools": [t.get("name") for t in tools],
        "exposed_prompt_count": len(prompts),
        "exposed_prompts": [p.get("name") for p in prompts],
    }
    stream.write(json.dumps(report, indent=2) + "\n")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.print_config:
        cfg = render_config(
            args.print_config,
            endpoint=args.endpoint,
            mode=args.mode,
            allow_purchase=args.allow_purchase,
        )
        print(json.dumps(cfg, indent=2))
        return 0

    cache = DiskCache(cache_dir=Path(args.cache_dir), enabled=not args.no_cache)
    if args.clear_cache:
        removed = cache.clear()
        print(f"Cleared {removed} cached file(s) from {cache.cache_dir}")
        return 0

    api_key = os.environ.get("NOLAND_API_KEY", "").strip() or None
    pass_token = os.environ.get("NOLAND_PASS_TOKEN", "").strip() or None

    upstream = UpstreamMcpClient(
        endpoint=args.endpoint,
        api_key=api_key,
        pass_token=pass_token,
        timeout=args.timeout,
    )
    server = LocalMcpServer(
        upstream,
        cache=cache,
        mode=args.mode,
        allow_purchase=args.allow_purchase,
        offline=args.offline,
    )

    if args.check:
        return run_check(server)

    return server.run_stdio()


if __name__ == "__main__":
    raise SystemExit(main())
