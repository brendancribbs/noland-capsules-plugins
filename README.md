# Noland Context Capsules — Platform Distribution Plugins

One-click distribution packages for **Noland Context Capsules** ([capsules.nolandsoftwarellc.com](https://capsules.nolandsoftwarellc.com)), providing pre-coding SDK/API trap checks (`check_traps`) and verified reference data packs (`.zip` archives of CSV, JSON, and Markdown files) for AI agents.

All platform packages share one live Streamable HTTP MCP engine (`https://capsules.nolandsoftwarellc.com/mcp`) and never bundle any owner or customer API key.

### One-Click VS Code / GitHub Copilot Install

[![Install in VS Code](https://img.shields.io/badge/VS_Code-Install_Noland_Context_Capsules-0098FF?style=flat-square&logo=visualstudiocode&logoColor=white)](https://vscode.dev/redirect?url=vscode%3Amcp%2Finstall%3F%257B%2522name%2522%253A%2522noland-context-capsules%2522%252C%2522type%2522%253A%2522http%2522%252C%2522url%2522%253A%2522https%253A%252F%252Fcapsules.nolandsoftwarellc.com%252Fmcp%2522%257D)
[![Install in VS Code Insiders](https://img.shields.io/badge/VS_Code_Insiders-Install_Noland_Context_Capsules-24bfa5?style=flat-square&logo=visualstudiocode&logoColor=white)](https://vscode.dev/redirect?url=vscode-insiders%3Amcp%2Finstall%3F%257B%2522name%2522%253A%2522noland-context-capsules%2522%252C%2522type%2522%253A%2522http%2522%252C%2522url%2522%253A%2522https%253A%252F%252Fcapsules.nolandsoftwarellc.com%252Fmcp%2522%257D)

## Packages

| Platform | Directory | What's Included |
| :--- | :--- | :--- |
| **Google Antigravity** | [`antigravity/`](./antigravity/) | Native Antigravity plugin bundle (`plugin.json`, `mcp_config.json`, `skills/`, `rules/AGENTS.md`, `assets/logo.svg`), Marketplace listing copy, and install guide. |
| **OpenAI Codex** | [`codex/`](./codex/) | Native Codex plugin bundle (`.codex-plugin/plugin.json`, `.mcp.json`, `skills/`, `assets/logo.svg`), ready-to-upload `.zip`, and root `.agents/plugins/marketplace.json`. |
| **Grok Bot / Grok Build** | [`grok/`](./grok/) | Native Grok plugin bundle (`plugin.json`, `.mcp.json`, `skills/`, `assets/logo.svg`), install guide, and root `.grok-plugin/marketplace.json`. |
| **VS Code / GitHub Copilot** | [`vscode/`](./vscode/) | One-click `vscode:mcp/install` links, Official MCP Registry `server.json` (`v1.1.0`), and automated GitHub OIDC publish workflow (`.github/workflows/publish-mcp-registry.yml`). |
| **Perplexity** | [`perplexity/`](./perplexity/) | Remote Streamable HTTP connector guide (Web, Mac App, Agent API) and ready-to-submit Connector Proposal copy (`PROPOSAL.md`). |
| **Cognition Devin / Windsurf** | [`devin/`](./devin/) | Ready-to-use `mcp_config.json`, `SKILL.md`, and setup guide for Devin, Devin Desktop, and Windsurf (`Customize → MCPs`). |
| **ChatGPT (OpenAI Apps)** | [`chatgpt/`](./chatgpt/) | Guideline 5.1–compliant `/mcp/readonly` directory listing copy (`LISTING.md`), test cases, and optional Apps SDK wrapper. |
| **Anthropic Claude** | [`claude/`](./claude/) | Remote Connector listing copy, Claude Desktop `.mcpb` bundle, and Claude Code plugin manifest. |

## Proposals (Design Only — Not Deployed)

- [`PROPOSALS/subscribe-feature.md`](./PROPOSALS/subscribe-feature.md) — Architecture proposal for automated weekly refresh notifications and capsule update subscriptions.
- [`PROPOSALS/server-changes-for-platforms.md`](./PROPOSALS/server-changes-for-platforms.md) — Backend updates for public directories and optional OAuth 2.1.

## Licensing & Auth

- **Capsule Data License:** `Noland-Commercial-Use-1.0` (redistribution of capsule data is not allowed; see `LICENSE.txt` inside every pack and [Terms of Sale](https://capsules.nolandsoftwarellc.com/terms)).
- **Authentication:** Free catalog search, manifest/sample previews, free sample packs, and the free trap pack work anonymously. Paid packs remain paywalled behind Stripe Checkout (`buy_capsule`), prepaid `ncc_` credits keys, or `ncp_` All Access pass tokens.
- **Publisher:** Noland Software LLC — [Privacy Policy](https://capsules.nolandsoftwarellc.com/privacy) · [Terms of Sale](https://capsules.nolandsoftwarellc.com/terms) · [Refunds](https://capsules.nolandsoftwarellc.com/refunds)
