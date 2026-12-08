# Noland Context Capsules — Google Antigravity Plugin

This folder contains a native **Google Antigravity Plugin** (`plugin/`) ready for local installation, Git-URL installation, or submission to the **Antigravity Plugin Marketplace** (`antigravity-plugins-partners`).

## Official Docs Referenced

- Antigravity Plugins overview: `https://antigravity.google/docs/plugins`
- Building & submitting Antigravity Plugins: `https://antigravity.google/docs/build-plugins`
- Antigravity Customization System (`plugin.json`, `mcp_config.json`, `skills/`, `rules/AGENTS.md`)

## Installation Options

### Option 1: Install from the Antigravity Plugin Marketplace *(once published)*
1. Open **Customizations → Marketplace** in the Antigravity sidebar.
2. Search for **Noland Context Capsules** and click **Add / Install**.

Or via CLI:
```bash
agy plugin install noland-context-capsules@antigravity-plugins-partners
```

### Option 2: Install Directly from Git *(after pushing to a public repo)*
```bash
agy plugin install https://github.com/brendancribbs/noland-capsules-plugins
```

### Option 3: Local Install for Testing Today
Copy `antigravity/plugin/` into your global Antigravity plugins directory (or `.agents/plugins/` in a specific workspace):

- **macOS / Linux**:
  ```bash
  cp -R ./antigravity/plugin ~/.gemini/config/plugins/noland-context-capsules
  ```
- **Windows (PowerShell)**:
  ```powershell
  Copy-Item -Recurse -Force .\antigravity\plugin "$HOME\.gemini\config\plugins\noland-context-capsules"
  ```

Antigravity auto-discovers the plugin immediately. Open **Customizations** in the sidebar to confirm `Noland Context Capsules` is enabled.

### Optional: Using Your Personal Noland Context Capsules Key
By default, `plugin/mcp_config.json` connects keyless to `https://capsules.nolandsoftwarellc.com/mcp` (supports `search_capsules`, `preview_capsule`, `check_capsule_rows`, `request_capsule`, `buy_capsule`, and free sample downloads via `sample_url`).

If you have a personal key from `https://capsules.nolandsoftwarellc.com/credits` or `/all-access` and want in-agent `download_capsule` file reads, you can point `mcp_config.json` to the local TypeScript stdio bridge in `../claude/desktop-mcpb/dist/index.js` with `NOLAND_CAPSULES_API_KEY` set in your local environment (never commit your key).

## Validation & Live Testing

1. Validate the plugin manifest with the Antigravity CLI (when `agy` is installed):
   ```bash
   agy plugin validate --strict ./antigravity/plugin
   ```
2. Verify the live endpoint responds to the plugin's configured URL (`https://capsules.nolandsoftwarellc.com/mcp`) by running the live test in `../chatgpt` or `../claude/desktop-mcpb`, or by asking Antigravity:
   > *"Search Noland Context Capsules for the free LLM and cloud GPU pricing pack and check its freshness dates."*
