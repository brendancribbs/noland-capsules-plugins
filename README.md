# Noland Context Capsules — Platform Distribution Plugins

One-click distribution packages for **Noland Context Capsules** ([capsules.nolandsoftwarellc.com](https://capsules.nolandsoftwarellc.com)), a digital store selling verified reference data packs for AI agents. Each capsule is a downloadable `.zip` of CSV, JSON, and Markdown files (pricing tables, specs, lists, regulations, benchmarks, and similar), source-verified and refreshed on a schedule.

All platform packages share one live backend engine (`https://capsules.nolandsoftwarellc.com/mcp`) and never bundle any owner or customer API key.

## Packages

| Platform | Directory | What's Included |
| :--- | :--- | :--- |
| **ChatGPT (OpenAI Apps SDK)** | [`chatgpt/`](./chatgpt/) | TypeScript Apps SDK server wrapping the live endpoint with an interactive widget, domain-challenge route, live test suite, directory listing copy, and install guide. |
| **Anthropic Claude** | [`claude/`](./claude/) | Remote Connector Directory listing (`claude/remote-connector/`), Claude Desktop `.mcpb` extension (`claude/desktop-mcpb/`), and Claude Code plugin + skill + marketplace manifest (`claude/claude-code-plugin/`). |
| **Google Antigravity** | [`antigravity/`](./antigravity/) | Native Antigravity plugin bundle (`plugin.json`, `mcp_config.json`, `skills/`, `rules/`, `assets/logo.svg`), Marketplace listing copy, and install guide. |

## Proposals (Design Only — Not Deployed)

- [`PROPOSALS/subscribe-feature.md`](./PROPOSALS/subscribe-feature.md) — Architecture proposal for automated weekly refresh notifications and capsule update subscriptions.
- [`PROPOSALS/server-changes-for-platforms.md`](./PROPOSALS/server-changes-for-platforms.md) — Minimal proposed backend updates (OpenAI domain challenge route, keyless free-pack file download, optional OAuth 2.1 for public directories) with unified diffs.

## Licensing & Auth

- **Capsule Data License:** `Noland-Commercial-Use-1.0` (redistribution of capsule data is not allowed; see `LICENSE.txt` inside every pack and [Terms of Sale](https://capsules.nolandsoftwarellc.com/terms)).
- **Authentication:** Optional per-user key passed via `Authorization: Bearer <key>` (or `X-Api-Key: <key>`), never in URLs. Free packs work without paying; paid packs use Stripe Checkout via `buy_capsule`.
- **Publisher:** Noland Software LLC (Livingston, TX) — [Privacy Policy](https://capsules.nolandsoftwarellc.com/privacy) · [Terms of Sale](https://capsules.nolandsoftwarellc.com/terms) · [Refunds](https://capsules.nolandsoftwarellc.com/refunds)
