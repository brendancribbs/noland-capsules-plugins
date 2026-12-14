# Perplexity Connector Proposal — Noland Context Capsules

> Official Perplexity channels:
> - Help Center: search **"Submit a Connector Proposal"** at `https://www.perplexity.ai/hub/help-center` for the Connector Proposal Google Form
> - Direct Partnerships / Connectors email: `connectors@perplexity.ai`

---

## Ready-to-Paste Proposal Form Fields

- **Company Name:** `Noland Software LLC`
- **Company Website:** `https://capsules.nolandsoftwarellc.com`
- **Primary Contact:** `brendancribbs@gmail.com` / `support@nolandsoftwarellc.com`
- **Product / Service Name:** `Noland Context Capsules`
- **Remote MCP Server URL:** `https://capsules.nolandsoftwarellc.com/mcp` *(also offers strictly read-only `/mcp/readonly`)*
- **Transport:** `Streamable HTTP` (stateless HTTPS `POST`, JSON-RPC 2.0, MCP protocol `2025-06-18`)
- **Authentication:** Public / None required for catalog search, manifest/schema previews, free sample packs, and the free pre-coding trap pack. Optional Bearer / `X-Api-Key` / `X-Pass-Token` supported for paid credits/pass holders.
- **Origin Allowlist:** `https://www.perplexity.ai` and `https://perplexity.ai` explicitly allowlisted with exact-origin CORS and `OPTIONS` preflight.

### Use Case & Customer Value
Noland Context Capsules gives Perplexity users and researchers instant access to dated, source-checked reference datasets (`.zip` archives of CSV, JSON, and Markdown files) and pre-coding SDK/API trap checks (`check_traps`)—covering published cloud GPU and AI model rates, rate limits, compliance schedules, tax/VAT thresholds, browser compatibility baselines, and test fixtures. Every dataset includes primary-source provenance, `VERIFIED`/`PARTIAL`/`UNVERIFIED` row counts, `verified_at` dates, `valid_until` expiry windows, and SHA-256 checksums so answers stay auditable instead of relying on stale scraped pages.

### Technical & Security Documentation Links
- **MCP Server Card & Discovery:** `https://capsules.nolandsoftwarellc.com/.well-known/mcp.json`
- **Official MCP Registry Manifest:** `https://capsules.nolandsoftwarellc.com/.well-known/mcp/server.json` (`com.nolandsoftwarellc.capsules/store` v1.1.0)
- **OpenAPI Specification:** `https://capsules.nolandsoftwarellc.com/openapi.json`
- **Developer Guide & Quickstart:** `https://capsules.nolandsoftwarellc.com/guide`
- **Public Plugins Repo:** `https://github.com/brendancribbs/noland-capsules-plugins/tree/main/perplexity`
- **Privacy Policy:** `https://capsules.nolandsoftwarellc.com/privacy`
- **Terms of Sale:** `https://capsules.nolandsoftwarellc.com/terms`

---

## Ready-to-Send Email Draft (`connectors@perplexity.ai`)

**Subject:** Remote MCP Connector Proposal — Noland Context Capsules (`capsules.nolandsoftwarellc.com/mcp`)

Hi Perplexity Connectors Team,

I’d like to propose **Noland Context Capsules** (`https://capsules.nolandsoftwarellc.com`) as a remote MCP connector in Perplexity’s Plugins / Connectors catalog.

- **What it does:** Connects over stateless Streamable HTTP MCP to provide 65+ dated, source-checked reference datasets (cloud compute/AI model rates, compliance schedules, tax thresholds, browser compatibility, test fixtures) and pre-coding SDK/API trap checks (`check_traps`). Every dataset includes primary-source provenance, `verified_at`/`valid_until` freshness dates, and SHA-256 checksums.
- **Live Remote MCP URL:** `https://capsules.nolandsoftwarellc.com/mcp` (Streamable HTTP, `tools/list` and all 8 tools declare explicit `readOnlyHint`, `destructiveHint`, and `openWorldHint` annotations; `https://www.perplexity.ai` and `https://perplexity.ai` origins are allowlisted). We also host a strictly read-only endpoint at `https://capsules.nolandsoftwarellc.com/mcp/readonly`.
- **Zero-friction testing:** No credentials required to test catalog search, manifest previews, free sample packs, or the free trap pack. Optional `API Key` auth is supported for paid pass/credit holders.
- **Docs & Policies:** Guide (`https://capsules.nolandsoftwarellc.com/guide`), OpenAPI (`https://capsules.nolandsoftwarellc.com/openapi.json`), Privacy (`https://capsules.nolandsoftwarellc.com/privacy`), Terms (`https://capsules.nolandsoftwarellc.com/terms`), GitHub (`https://github.com/brendancribbs/noland-capsules-plugins`).

Happy to complete any security questionnaire or provide test keys if helpful.

Best regards,
Brendan Cribbs
Noland Software LLC
