# Noland Context Capsules — OpenAI Codex Plugin

Native plugin bundle for **OpenAI Codex** (desktop app, IDE extension, and CLI).

## Option 1: Install Right Now via Codex Plugin Marketplace (No Review Wait)

This repository includes `.agents/plugins/marketplace.json`, so any Codex user can install the plugin today without copying JSON:

```bash
codex plugin marketplace add brendancribbs/noland-capsules-plugins
codex plugin add noland-context-capsules@noland-software-plugins
```

Or connect the MCP endpoint directly via CLI:
```bash
codex mcp add noland-context-capsules --url https://capsules.nolandsoftwarellc.com/mcp
```

## Option 2: Submit to OpenAI’s Official Plugins Directory (Plugins Tab)

1. Use the pre-built archive `codex/noland-context-capsules-codex-plugin.zip` (it contains `plugin.json`, `.mcp.json`, `skills/`, `assets/logo.svg`, and `README.md` at the ZIP root).
2. In the Codex / ChatGPT desktop app (or OpenAI developer dashboard), open the **Plugins** tab → **Upload plugin** and upload `noland-context-capsules-codex-plugin.zip`.
3. Complete OpenAI's domain verification (`GET https://capsules.nolandsoftwarellc.com/.well-known/openai-apps-challenge` via `OPENAI_APPS_CHALLENGE_TOKEN` on the store server) if prompted, then submit for review.
   - *Note:* If OpenAI's public directory review asks for the read-only, commerce-free endpoint under Guideline 5.1, change `url` in `codex/plugin/.mcp.json` from `/mcp` to `https://capsules.nolandsoftwarellc.com/mcp/readonly` and re-zip.
