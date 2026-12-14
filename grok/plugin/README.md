# Noland Context Capsules — Grok Plugin

Connect Grok and Grok Bot directly to **Noland Context Capsules** ([capsules.nolandsoftwarellc.com](https://capsules.nolandsoftwarellc.com)) over Streamable HTTP MCP (`https://capsules.nolandsoftwarellc.com/mcp`) with zero manual config.

## What's Included

- **Remote MCP Server (`.mcp.json`)**: Connects anonymously to `https://capsules.nolandsoftwarellc.com/mcp` exposing all 8 live tools (`search_capsules`, `preview_capsule`, `check_traps`, `buy_capsule`, `check_capsule_rows`, `report_capsule_outcome`, `request_capsule`, `report_hallucination`).
- **Skill (`skills/noland-context-capsules/SKILL.md`)**: Guides Grok through pre-coding `check_traps`, catalog search/preview/`valid_until` verification, SHA-256 verification, safe Stripe Checkout handling, rate limits, and licensing.

## Privacy, Terms & License

- Privacy Policy: https://capsules.nolandsoftwarellc.com/privacy
- Terms of Sale: https://capsules.nolandsoftwarellc.com/terms
- License: `Noland-Commercial-Use-1.0` (redistribution not allowed; reference data only, not legal, tax, or compliance advice).
