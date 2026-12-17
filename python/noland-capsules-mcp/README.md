# noland-capsules-mcp

First-party local `stdio` MCP bridge, freshness-aware disk cache, and capsule ZIP verifier for **[Noland Context Capsules](https://capsules.nolandsoftwarellc.com)**.

Built with **zero external runtime dependencies** (Python 3.10+ standard library only) so `uvx noland-capsules-mcp` starts fast and works reliably with local AI hosts such as **Ollama (`ollmcp`)**, **LM Studio**, **Goose**, **Cline**, **Roo Code**, and **Claude Code via Ollama**.

> Prefer zero local Python packages? You can also connect directly to `https://capsules.nolandsoftwarellc.com/mcp` via Streamable HTTP (Open WebUI v0.6.31+) or `npx -y mcp-remote`. See the Local AI Integration Guide for both paths.

## Why Use This Wrapper for Local Models?

- **Lean tool surface for 7B–14B models (`--mode safe`, default):** Exposes 6 focused tools (`check_traps`, `preflight_project`, `search_capsules`, `preview_capsule`, `check_capsule_rows`, and `verify_local_capsule`) instead of overwhelming smaller models with purchasing and reporting endpoints.
- **Purchase guardrail:** `buy_capsule` is disabled by default so a local model cannot accidentally trigger orders or spend credits. Opt in explicitly with `--allow-purchase` (or `NOLAND_ALLOW_PURCHASE=1`).
- **Freshness-aware disk cache:** Caches trap checks, preflight results, searches, and previews under `~/.cache/noland-capsules`, automatically expiring cached previews once `valid_until` passes (UTC).
- **Secret-safe auth injection:** Reads optional `NOLAND_API_KEY` (`ncc_...`) and `NOLAND_PASS_TOKEN` (`ncp_...`) from environment variables and sends them as HTTP headers (`X-Api-Key` / `X-Pass-Token`) without exposing secrets to the local model prompt or cache filenames.
- **Built-in `verify_local_capsule` tool:** Verifies SHA-256 checksums, inspects `manifest.json` (`valid_until`, version, schemas) and `USAGE_POLICY.json` safely in-memory without extracting untrusted archives to disk.
- **Works anonymously out of the box:** No API key is needed for catalog search, capsule previews, free samples, `preflight_project`, or the free Anthropic trap pack.

## Quick Start

### 1. Prepare Ollama

Use a `tools`-tagged model (`qwen3.5:9b`, `qwen3`, `llama3.2`, `gemma4`) and increase Ollama's context window so MCP tool schemas fit comfortably:

```bash
OLLAMA_CONTEXT_LENGTH=64000 ollama serve
```

### 2. Add to Your `mcpServers` Config

**Anonymous (free tier, no key needed):**

```json
{
  "mcpServers": {
    "noland-context-capsules": {
      "command": "uvx",
      "args": ["noland-capsules-mcp"]
    }
  }
}
```

**With an All Access Pass (`ncp_...`) or Prepaid Credits Key (`ncc_...`):**

```json
{
  "mcpServers": {
    "noland-context-capsules": {
      "command": "uvx",
      "args": ["noland-capsules-mcp"],
      "env": {
        "NOLAND_PASS_TOKEN": "ncp_your_pass_token_here",
        "NOLAND_API_KEY": "ncc_live_your_credits_key_here"
      }
    }
  }
}
```

### 3. Run Against Ollama (`ollmcp`)

```bash
uvx ollmcp -j servers.json -m qwen3.5:9b
```

## CLI Options & Modes

| Flag / Env Var | Default | Description |
| :--- | :--- | :--- |
| `--mode safe\|readonly\|full` (`NOLAND_MODE`) | `safe` | `safe`: 6 read/check tools (recommended for local models). `readonly`: 3 catalog/verify tools. `full`: all upstream tools + local verifier. |
| `--allow-purchase` (`NOLAND_ALLOW_PURCHASE=1`) | `false` | Enables `buy_capsule` (and `report_capsule_outcome` in `safe` mode). |
| `--endpoint URL` (`NOLAND_MCP_URL`) | `https://capsules.nolandsoftwarellc.com/mcp` | Upstream Streamable HTTP MCP endpoint. |
| `--cache-dir PATH` (`NOLAND_CACHE_DIR`) | `~/.cache/noland-capsules` | Local disk cache directory. |
| `--no-cache` (`NOLAND_NO_CACHE=1`) | `false` | Bypass reading/writing the local disk cache. |
| `--offline` (`NOLAND_OFFLINE=1`) | `false` | Serve cached schemas/results and local zip verification without network calls. |
| `--timeout SECONDS` | `15.0` | HTTP request timeout in seconds. |
| `--check` | — | Test connectivity, print upstream server version & exposed tools, then exit. |
| `--clear-cache` | — | Delete all cached entries and exit. |
| `--print-config ollmcp\|lmstudio\|generic\|mcp-remote` | — | Print a ready-to-paste JSON snippet and exit. |

## Testing Connectivity

```bash
uvx noland-capsules-mcp --check
```

## Building & Publishing (Maintainers)

```bash
# Run unit & integration tests
uv run --python 3.12 python -m unittest discover -s tests -v

# Build wheel and sdist
uv build

# Publish to PyPI
uv publish
```

## Rate Limits & Licensing

- **Rate limits:** 120 searches/min, 60 orders/min, 5/hr for `request_capsule` and `report_hallucination`. HTTP `429` responses include `Retry-After`, which this client respects.
- **Software license:** MIT (`noland-capsules-mcp` client code).
- **Capsule data license:** `Noland-Commercial-Use-1.0` (redistribution of capsule data is not allowed; see [Terms of Sale](https://capsules.nolandsoftwarellc.com/terms)). Capsules are dated reference data and not legal, tax, or compliance advice.
