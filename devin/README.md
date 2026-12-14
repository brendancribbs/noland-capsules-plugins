# Noland Context Capsules — Cognition Devin / Devin Desktop (Windsurf)

Connect **Devin**, **Devin Desktop**, and **Windsurf** directly to **Noland Context Capsules** over stateless Streamable HTTP MCP (`https://capsules.nolandsoftwarellc.com/mcp`).

## Option 1: Add in Devin / Devin Desktop UI (`Customize → MCPs`)

1. Open **Devin** (`https://app.devin.ai`) or **Devin Desktop**.
2. Go to **Customize → MCPs** → click **+ New MCP**.
3. Select **HTTP** (Streamable HTTP) and enter:
   - **Name:** `Noland Context Capsules`
   - **URL:** `https://capsules.nolandsoftwarellc.com/mcp`
   - **Authentication:** None *(or add header `Authorization: Bearer <your-ncc-or-ncp-key>` for paid packs)*
4. Save—all 8 live tools (`search_capsules`, `preview_capsule`, `check_traps`, `buy_capsule`, `check_capsule_rows`, `report_capsule_outcome`, `request_capsule`, `report_hallucination`) are discovered automatically.

## Option 2: Config File (`mcp_config.json`) for Devin Desktop / Windsurf

Copy [`mcp_config.json`](./mcp_config.json) (or merge its entry) into:
- **Devin Desktop:** `~/.config/devin/mcp_config.json` (macOS/Linux) or `%APPDATA%\devin\mcp_config.json` (Windows)
- **Windsurf:** `~/.codeium/windsurf/mcp_config.json` (macOS/Linux) or `%USERPROFILE%\.codeium\windsurf\mcp_config.json` (Windows)

```json
{
  "mcpServers": {
    "noland-context-capsules": {
      "serverUrl": "https://capsules.nolandsoftwarellc.com/mcp"
    }
  }
}
```

*(Optional: drop [`skills/noland-context-capsules/SKILL.md`](./skills/noland-context-capsules/SKILL.md) into your workspace skills folder so Devin/Cascade automatically runs `check_traps` before coding.)*

## Option 3: Public Directory Submission

- **Windsurf Hub (instant community directory):** Submit `https://capsules.nolandsoftwarellc.com/mcp` and `https://github.com/brendancribbs/noland-capsules-plugins/tree/main/devin` at `https://windsurfhub.dev`.
- **Official MCP Registry & Glama:** Already live (`com.nolandsoftwarellc.capsules/store` `v1.1.0` + `/.well-known/glama.json`), which downstream Windsurf/Devin catalogs crawl automatically.
