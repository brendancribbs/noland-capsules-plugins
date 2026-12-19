# Claude Connectors Directory Listing — Noland Context Capsules

> Official Anthropic documentation referenced:
> - Claude Connectors Directory submission portal: `https://claude.ai/directory/manage`
> - Anthropic Remote MCP Server & Directory submission guidelines: `https://support.claude.com`

---

## Directory Metadata

- **Server Name** *(max 100 chars)*: `Noland Context Capsules` *(23 chars)*
- **URL Slug** *(permanent once published)*: `noland-context-capsules`
- **Remote Server URL**: `https://capsules.nolandsoftwarellc.com/mcp`
- **Transport**: Streamable HTTP (stateless HTTPS `POST`, port 443, protocol `2025-06-18`)
- **Authentication Mode**:
  - **Public / No Auth (ready today)**: No authentication required for `search_capsules`, `preview_capsule`, free `check_traps` pack, `preflight_project`, `check_capsule_rows`, `request_capsule`, `report_hallucination`, `report_capsule_outcome`, and `buy_capsule` (returns a Stripe Checkout link; a person always completes payment). Free sample packs include a direct `sample_url`.
  - **Optional future upgrade**: OAuth 2.1 + PKCE if you later want Claude web users to link paid `ncc_`/`ncp_` keys via OAuth.
- **One-Liner / Tagline** *(max 200 chars)*:
  `Pre-coding SDK/API trap checks (check_traps) and 65+ verified reference data packs (.zip of CSV, JSON, Markdown) for AI agents—refreshed on a schedule.` *(151 chars)*
- **Categories** *(select 1–5)*: `Developer Tools`, `Data & Analytics`, `Research`, `Productivity`
- **Documentation URL**: `https://capsules.nolandsoftwarellc.com/guide`
- **Privacy Policy URL**: `https://capsules.nolandsoftwarellc.com/privacy` *(verified live, HTTP 200)*
- **Terms of Sale URL**: `https://capsules.nolandsoftwarellc.com/terms` *(verified live, HTTP 200)*
- **Support Contact**: `support@nolandsoftwarellc.com` / `https://capsules.nolandsoftwarellc.com/request`

---

## Description *(max 2,000 chars)*

Noland Context Capsules provides pre-coding SDK/API trap checks (`check_traps`) and 65+ dated, source-checked reference datasets packaged as checksummed `.zip` archives of CSV, JSON, and Markdown files—covering published cloud GPU and AI model rates, rate limits, technical specifications, compliance schedules, tax/VAT thresholds, browser compatibility baselines, and test fixtures.

Connect Noland Context Capsules to Claude to:
- **Catch SDK and API traps before coding** (`check_traps`)—spot removed endpoints, breaking defaults, and deprecated parameters with exact replacements and error signatures (the Anthropic API migration trap pack is free for everyone).
- **Search 65+ structured reference packs** (`search_capsules`)—including free sample packs such as the LLM and GPU Published Price Reference and Browser Support Decisions.
- **Preview manifests and sample rows** (`preview_capsule`)—inspect exact `VERIFIED`, `PARTIAL`, and `UNVERIFIED` row counts, `verified_at` dates, `valid_until` expiry windows, file schemas, and SHA-256 checksums.
- **Validate rows against evidence rules** (`check_capsule_rows`) on capsule-standard-1.1 packs.
- **Start one-time purchases via Stripe Checkout** (`buy_capsule`)—a human always completes payment on Stripe, with no recurring subscription required unless you choose All Access.
- **Request new datasets or report suspected SDK traps** (`request_capsule`, `report_hallucination`).

All capsule data is licensed under **Noland-Commercial-Use-1.0** (redistribution of the data is not allowed). Capsules are dated reference data compiled from public sources and are not legal, tax, or compliance advice.

---

## Example Prompts

1. `Before I write code against the Anthropic SDK messages API, run check_traps in Noland Context Capsules.`
2. `Search Noland Context Capsules for the free LLM and cloud GPU pricing pack and check its verified_at and valid_until dates.`
3. `Preview the EU AI Act compliance schedule pack and summarize its file schemas and row verification counts.`

---

## Icon & Screenshot Specifications

- **Directory Icon**: Square high-resolution SVG/PNG (`../desktop-mcpb/icon.svg` or `https://capsules.nolandsoftwarellc.com/icon-512.png`), high contrast on both light and dark themes.

---

## Pre-Submission Technical Audit (Verified Against Live Endpoint)

| Requirement | Status | Live Evidence |
| :--- | :---: | :--- |
| Public HTTPS on port 443 | Pass | `https://capsules.nolandsoftwarellc.com/mcp` (Streamable HTTP, HTTP 200) |
| Tool `title` on every tool | Pass | All 9 live tools include explicit `title` fields |
| Explicit `readOnlyHint`, `destructiveHint`, `openWorldHint` on every tool | Pass | All 9 live tools declare explicit booleans for all three hints |
| Exact-match Claude Origin allowlist | Ready (`feat/claude-origins`) | `https://claude.ai` and `https://claude.com` allowlisted with exact-origin CORS |
| Public Privacy Policy & Docs URLs | Pass | `/privacy`, `/terms`, and `/guide` all return HTTP 200 |
| Response latency < 10s | Pass | `initialize`, `tools/list`, `search_capsules`, `preview_capsule`, `check_traps` respond in < 1s |
| Manual custom-connector test in Claude | Required before Submit | Add as Custom Connector in Claude Settings → Connectors and test tools first |
