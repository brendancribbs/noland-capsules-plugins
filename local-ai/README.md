# Noland Context Capsules — Local AI & Ollama Integration

Connect local AI agents (**Ollama**, **LM Studio**, **Open WebUI**, **Goose**, **Cline**, **Roo Code**, or custom Python loops) to **[Noland Context Capsules](https://capsules.nolandsoftwarellc.com)** using whichever setup fits your workflow best.

All options use the same live stateless Streamable HTTP MCP server (`https://capsules.nolandsoftwarellc.com/mcp`) and work **anonymously out of the box** for catalog search, capsule previews, free samples, `preflight_project`, and the free Anthropic trap pack.

## Choose Your Integration Path

| Path | Setup Time | Custom Code | Local Disk Cache & ZIP Verifier | Best For |
| :--- | :--- | :--- | :--- | :--- |
| **Option 1A: Direct Streamable HTTP** (Open WebUI, LM Studio) | ~30 sec | None | No | Browser UIs & clients that natively speak Streamable HTTP MCP |
| **Option 1B: `mcp-remote` JSON Snippet** (`ollmcp`, Goose, Cline) | ~1 min | None | No | Instant `stdio` bridge with zero Python install; always mirrors live server tools |
| **Option 2: `uvx noland-capsules-mcp` Wrapper** | ~1 min | None | **Yes** (`valid_until`-aware cache + `verify_local_capsule` + purchase guardrail) | Quantized 7B–14B local models, offline cache fallback, and secret-safe env auth |
| **Option 3: Custom Python Ollama Bridge** (`examples/ollama_bridge.py`) | ~2 min | Ready to edit | Optional | Embedding Context Capsules into your own local Python agent or daemon |

---

## Step 0: Prepare Your Local Ollama Model

Two Ollama settings determine whether MCP tool calls work reliably:

1. **Pick a `tools`-tagged model:** Use an open-weight model with native tool-calling support (for example `qwen3.5:9b`, `qwen3`, `llama3.2`, or `gemma4`).
2. **Raise the context window:** Ollama's default 2k–4k context window is too small for MCP tool schemas plus returned payloads. Start Ollama with 32k–64k context:

```bash
OLLAMA_CONTEXT_LENGTH=64000 ollama serve
```

> **Tip for 7B–14B models:** Smaller quantized models perform noticeably better with 3–6 focused tools than 9+. Use **Option 2 (`uvx noland-capsules-mcp`)** (defaults to 6 safe read/check tools) or the read-only endpoint (`https://capsules.nolandsoftwarellc.com/mcp/readonly`, 3 catalog tools).

---

## Option 1: Zero-Code Integration (Instant Rollout)

### Open WebUI (v0.6.31+) — Native Streamable HTTP

1. Open **Admin Settings → Integrations → External Tool Servers**.
2. Click **+ Add Connection**.
3. Set **Type** to **MCP (Streamable HTTP)**.
4. Set **URL** to `https://capsules.nolandsoftwarellc.com/mcp` (or `https://capsules.nolandsoftwarellc.com/mcp/readonly` for catalog-only read access).
5. Leave authentication blank for anonymous free access, or add a header for paid packs:
   - **All Access Pass (`ncp_...`):** Header `X-Pass-Token: ncp_...` (or `Authorization: Bearer ncp_...`)
   - **Prepaid Credits (`ncc_...`):** Header `X-Api-Key: ncc_...` (or `Authorization: Bearer ncc_...`)

### LM Studio — Native Remote URL

Add to your LM Studio `mcp.json` (see [`configs/lmstudio.mcp.json`](./configs/lmstudio.mcp.json)):

```json
{
  "mcpServers": {
    "noland-context-capsules": {
      "url": "https://capsules.nolandsoftwarellc.com/mcp"
    }
  }
}
```

### `ollmcp`, Goose, Cline, Roo Code — Copy-Paste `mcp-remote`

For `stdio`-only local MCP hosts, [`mcp-remote`](https://www.npmjs.com/package/mcp-remote) bridges local `stdio` to our stateless Streamable HTTP endpoint.

**Anonymous (free tier, no key needed)** — [`configs/mcp-remote.anonymous.json`](./configs/mcp-remote.anonymous.json):

```json
{
  "mcpServers": {
    "noland-context-capsules": {
      "command": "npx",
      "args": [
        "-y",
        "mcp-remote",
        "https://capsules.nolandsoftwarellc.com/mcp"
      ]
    }
  }
}
```

**With All Access Pass (`ncp_...`) or Prepaid Credits (`ncc_...`)** — [`configs/mcp-remote.authenticated.json`](./configs/mcp-remote.authenticated.json):

```json
{
  "mcpServers": {
    "noland-context-capsules": {
      "command": "npx",
      "args": [
        "-y",
        "mcp-remote",
        "https://capsules.nolandsoftwarellc.com/mcp",
        "--header",
        "X-Pass-Token:${NOLAND_PASS_TOKEN}"
      ],
      "env": {
        "NOLAND_PASS_TOKEN": "ncp_your_pass_token_here"
      }
    }
  }
}
```

*(For a prepaid credits key `ncc_live_...`, use [`configs/mcp-remote.credits.json`](./configs/mcp-remote.credits.json) with `X-Api-Key:${NOLAND_API_KEY}`, or pass both `--header` flags to combine credentials — omit any header whose env var is not set so the server doesn't reject a placeholder value with `401`.)*

Launch against Ollama in one command with `ollmcp`:

```bash
uvx ollmcp -j configs/mcp-remote.anonymous.json -m qwen3.5:9b
```

---

## Option 2: First-Party `uvx` Wrapper (`noland-capsules-mcp`)

If you want **local disk caching**, **built-in SHA-256 / `valid_until` ZIP verification**, and **small-model safety guardrails**, use the official zero-dependency Python package `noland-capsules-mcp`.

### What It Adds Over `mcp-remote`

- **Lean safe default (`--mode safe`):** Exposes 6 focused tools (`check_traps`, `preflight_project`, `search_capsules`, `preview_capsule`, `check_capsule_rows`, `verify_local_capsule`) tuned for 7B–14B local models.
- **Purchase guardrail:** `buy_capsule` is disabled by default so a local model cannot accidentally create orders or spend credits. Opt in explicitly with `--allow-purchase` or `NOLAND_ALLOW_PURCHASE=1`.
- **Freshness-aware cache (`~/.cache/noland-capsules`):** Caches read-only responses locally and automatically invalidates cached capsule previews once `valid_until` passes (UTC). Supports `--offline` fallback.
- **Secret-safe auth:** Reads `NOLAND_PASS_TOKEN` and `NOLAND_API_KEY` from environment variables and injects `X-Pass-Token` / `X-Api-Key` headers without exposing keys to the model prompt or cache files.
- **`verify_local_capsule` tool:** Verifies SHA-256 checksums, `manifest.json` (`valid_until`, version), `USAGE_POLICY.json`, and `data/*.csv` summaries in-memory without extracting untrusted ZIPs to disk.

### Copy-Paste Config

**Anonymous** — [`configs/uvx-wrapper.anonymous.json`](./configs/uvx-wrapper.anonymous.json):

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

**Authenticated** — [`configs/uvx-wrapper.authenticated.json`](./configs/uvx-wrapper.authenticated.json):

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

Test connectivity and view exposed tools at any time:

```bash
uvx noland-capsules-mcp --check
```

Launch with `ollmcp`:

```bash
uvx ollmcp -j configs/uvx-wrapper.anonymous.json -m qwen3.5:9b
```

---

## Option 3: Custom Python Ollama Agent Loop

See [`examples/ollama_bridge.py`](./examples/ollama_bridge.py) — a standalone, **zero-dependency** Python 3.10+ script that connects local Ollama (`/api/chat`) directly to `https://capsules.nolandsoftwarellc.com/mcp` over stateless Streamable HTTP JSON-RPC 2.0:

```bash
python examples/ollama_bridge.py --model qwen3.5:9b "Check for traps before I write Stripe webhook code in FastAPI"
```

---

## Recommended Local System Prompt

Paste [`SYSTEM_PROMPT.md`](./SYSTEM_PROMPT.md) into Open WebUI, LM Studio, or your local agent's system instructions (~150 tokens) so local models consistently run trap checks, honor `valid_until` and `UNKNOWN` cells, and never trigger purchases unprompted.

## Rate Limits & Licensing

- **Rate limits:** 120 searches/min, 60 orders/min, 5/hr for `request_capsule` and `report_hallucination`. HTTP `429` includes `Retry-After`.
- **Capsule Data License:** `Noland-Commercial-Use-1.0` (redistribution of capsule data is not allowed; see [Terms of Sale](https://capsules.nolandsoftwarellc.com/terms)). Capsules are dated reference data and not legal, tax, or compliance advice.
