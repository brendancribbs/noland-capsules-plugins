# Noland Context Capsules — OpenAI Codex Plugin

Connect OpenAI Codex directly to **Noland Context Capsules** ([capsules.nolandsoftwarellc.com](https://capsules.nolandsoftwarellc.com)) over Streamable HTTP MCP (`https://capsules.nolandsoftwarellc.com/mcp`) with zero manual config.

## What's Included

- **Remote MCP Server (`.mcp.json`)**: Connects anonymously to `https://capsules.nolandsoftwarellc.com/mcp` exposing all 8 live tools (`search_capsules`, `preview_capsule`, `check_traps`, `buy_capsule`, `check_capsule_rows`, `report_capsule_outcome`, `request_capsule`, `report_hallucination`).
- **Skill (`skills/noland-context-capsules/SKILL.md`)**: Teaches Codex to run `check_traps` before coding against external SDKs/APIs, check verified capsules before web scraping, verify `valid_until` and zip SHA-256 checksums, protect tokens, and require explicit user confirmation before any paid purchase.

## Keys & Paywall

Free catalog search, previews, free sample packs, and the Anthropic trap pack work out of the box with no login. Paid packs remain paywalled behind Stripe Checkout (`buy_capsule`), prepaid `ncc_` credits keys, or `ncp_` All Access pass tokens.

## Privacy, Terms & License

- Privacy Policy: https://capsules.nolandsoftwarellc.com/privacy
- Terms of Sale: https://capsules.nolandsoftwarellc.com/terms
- License: `Noland-Commercial-Use-1.0` (redistribution not allowed; reference data only, not legal, tax, or compliance advice).
