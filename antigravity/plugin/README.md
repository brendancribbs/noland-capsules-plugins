# Noland Context Capsules Plugin for Google Antigravity

Connects Google Antigravity to **Noland Context Capsules** ([capsules.nolandsoftwarellc.com](https://capsules.nolandsoftwarellc.com)), a digital store selling verified reference data packs for AI agents. Each capsule is a downloadable `.zip` of CSV, JSON, and Markdown files (pricing tables, specs, lists, regulations, benchmarks, and similar), source-verified and refreshed on a schedule.

## What's Included

- **Remote Tool Connection (`mcp_config.json`)**: Connects over Streamable HTTP to `https://capsules.nolandsoftwarellc.com/mcp` with zero local dependencies.
- **Agent Skill (`skills/noland-context-capsules/SKILL.md`)**: Guides Antigravity to search verified packs before ad-hoc web scraping and to verify checksums, freshness dates, and row evidence.
- **Workspace Rule (`rules/AGENTS.md`)**: Ensures `UNKNOWN`/`UNVERIFIED` cells are never coerced and paid purchases require explicit user confirmation.

## Privacy, Terms & License

- Privacy Policy: https://capsules.nolandsoftwarellc.com/privacy
- Terms of Sale: https://capsules.nolandsoftwarellc.com/terms
- Capsule Data License: `Noland-Commercial-Use-1.0` (redistribution of capsule data is not allowed)
