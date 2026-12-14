# Noland Context Capsules — Grok / Grok Bot Plugin

Native plugin bundle and marketplace manifest for **Grok**, **Grok Bot**, and **Grok Build**.

## Option 1: Install Right Now via Custom Connector or Grok Marketplace

- **In Grok Web (`grok.com/connectors`):**
  1. Open https://grok.com/connectors
  2. Click **New Connector → Custom**
  3. Enter MCP Server URL: `https://capsules.nolandsoftwarellc.com/mcp` (Streamable HTTP, no authentication required)
- **Via Grok CLI / Grok Build:**
  ```bash
  grok plugin marketplace add brendancribbs/noland-capsules-plugins
  grok plugin install noland-context-capsules --trust
  ```

## Option 2: Submit to the Official Grok Plugin Marketplace

Submit via https://grok.com/marketplace/submit-a-plugin using:
- **Plugin / Organization Name:** `Noland Context Capsules` / `Noland Software LLC`
- **Repository URL:** `https://github.com/brendancribbs/noland-capsules-plugins` (plugin folder: `grok/plugin`)
- **Remote MCP Server URL:** `https://capsules.nolandsoftwarellc.com/mcp`
- **Logo URL:** `https://capsules.nolandsoftwarellc.com/icon-512.png` (or `grok/plugin/assets/logo.svg`)
- **Homepage / Docs:** `https://capsules.nolandsoftwarellc.com`
- **Privacy / Terms:** `https://capsules.nolandsoftwarellc.com/privacy` · `https://capsules.nolandsoftwarellc.com/terms`
