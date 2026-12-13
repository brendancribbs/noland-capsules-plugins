# Noland Context Capsules Plugin for Google Antigravity

Connects Google Antigravity directly to **Noland Context Capsules** ([capsules.nolandsoftwarellc.com](https://capsules.nolandsoftwarellc.com)) over Streamable HTTP MCP with zero local setup or manual JSON config.

## What's Included

- **Remote MCP Server (`store`)**: Connects anonymously out of the box to `https://capsules.nolandsoftwarellc.com/mcp`.
- **Agent Skill (`skills/noland-context-capsules/SKILL.md`)**: Guides Antigravity through pre-coding `check_traps`, catalog search & freshness checks (`valid_until`), safe Stripe Checkout, SHA-256 download verification, and outcome reporting.
- **Workspace Rule (`rules/AGENTS.md`)**: Enforces trap checks, evidence integrity (`UNKNOWN`/`UNVERIFIED` handling), secret hygiene, rate-limit backoff, and licensing notices.

## Available MCP Tools

| Tool | Access | Description |
| :--- | :--- | :--- |
| `search_capsules` | Anonymous | Search available Context Capsules |
| `preview_capsule` | Anonymous | Preview capsule manifest, sample rows, and `valid_until` |
| `check_traps` | Free Anthropic pack anonymous; paid packs require `ncc_`/`ncp_` key | Pre-coding check for deprecated SDK/API patterns and known traps |
| `buy_capsule` | Anonymous (returns Stripe Checkout link) or `ncc_` credits key | Start checkout or purchase with prepaid credits |
| `check_capsule_rows` | Paid order ID + download token | Check standard-1.1 capsule rows against evidence rules |
| `report_capsule_outcome` | Paid order | Report outcome once after verifying a downloaded zip |
| `request_capsule` | Anonymous (5/hour) | Request a new dataset capsule |
| `report_hallucination` | Anonymous (5/hour) | Report a suspected AI/SDK trap |

## Keys & Passes

No sign-in or API key is required to install and use free tools or start a Stripe Checkout order. Paid packs remain paywalled—if you hold an `ncc_` prepaid credits key or `ncp_` All Access pass token, you can supply it when calling paid tools.

## Rate Limits, Privacy & License

- **Rate limits:** 120 searches/min, 60 orders/min, 5/hr for `request_capsule` and `report_hallucination` (`429` includes `Retry-After`).
- **Privacy Policy:** https://capsules.nolandsoftwarellc.com/privacy
- **Terms of Sale:** https://capsules.nolandsoftwarellc.com/terms
- **License:** `Noland-Commercial-Use-1.0` (redistribution of capsule data is not allowed; reference data only, not legal, tax, or compliance advice).
