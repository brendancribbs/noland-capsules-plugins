# Noland Context Capsules — Anthropic Claude Packages

Three distribution packages for Anthropic’s Claude ecosystem, all backed by the same live Streamable HTTP MCP server (`https://capsules.nolandsoftwarellc.com/mcp`, exposing all 9 live tools with explicit `readOnlyHint`/`destructiveHint`/`openWorldHint` annotations):

1. **[`remote-connector/LISTING.md`](./remote-connector/LISTING.md)** — Ready-to-submit listing copy and audit for the **Claude Connectors Directory** (`https://claude.ai/directory/manage` → **Submit new → MCP connector**).
2. **[`claude-code-plugin/`](./claude-code-plugin/)** — **Claude Code Plugin** (`.claude-plugin/plugin.json`, `marketplace.json`, `.mcp.json`, and `skills/noland-context-capsules/SKILL.md`), submittable via `https://claude.ai/directory/manage` → **Submit new → Plugin** or installable directly from GitHub.
3. **[`desktop-mcpb/`](./desktop-mcpb/)** — One-click **Claude Desktop Extension (`.mcpb`, manifest v0.3)** for optional local keychain API-key entry alongside keyless free-sample browsing.

---

## 1. Test & Submit: Claude Connectors Directory (`claude.ai`)

1. **Test as a Custom Connector first (required by Anthropic):**
   - In Claude (`claude.ai`), go to **Settings → Connectors → Add custom connector**.
   - Enter **Name:** `Noland Context Capsules` and **Remote MCP server URL:** `https://capsules.nolandsoftwarellc.com/mcp` (no authentication required).
   - Start a chat and test `check_traps`, `search_capsules`, and `preview_capsule`.
2. **Submit to the Public Connectors Directory:**
   - Open `https://claude.ai/directory/manage` → **Submit new → MCP connector**.
   - Paste the ready-made metadata, description, and example prompts from [`remote-connector/LISTING.md`](./remote-connector/LISTING.md).

## 2. Submit or Install: Claude Code Plugin

- **Official Directory:** Open `https://claude.ai/directory/manage` → **Submit new → Plugin**, connect GitHub, and select `brendancribbs/noland-capsules-plugins` (plugin folder: `claude/claude-code-plugin`).
- **Direct CLI / Local Test:**
  ```bash
  claude --plugin-dir ./claude/claude-code-plugin
  ```
  Or inside Claude Code:
  ```text
  /plugin marketplace add https://github.com/brendancribbs/noland-capsules-plugins
  /plugin install noland-context-capsules@noland-software-plugins
  ```

## 3. Optional: Claude Desktop Extension (`.mcpb`)

Double-click `desktop-mcpb/dist/noland-context-capsules.mcpb` (or drag into **Claude Desktop → Settings → Extensions**) to install locally with optional OS-keychain storage for an `ncc_` / `ncp_` key.
