# Claude Connectors Directory Listing — Noland Context Capsules

> Official Anthropic documentation referenced:
> - Claude Connectors Directory submission portal: `https://claude.ai/directory/manage`
> - Anthropic Remote MCP Server & Directory submission guidelines: `https://support.claude.com` (Connectors Directory / Remote MCP Servers)

---

## Directory Metadata

- **Server Name** *(max 100 chars)*: `Noland Context Capsules` *(23 chars)*
- **URL Slug** *(permanent once published)*: `noland-context-capsules`
- **Remote Server URL**: `https://capsules.nolandsoftwarellc.com/mcp`
- **Transport**: Streamable HTTP (stateless HTTPS `POST`, port 443)
- **Authentication Mode**:
  - **Public / Keyless submission (ready today)**: No authentication required for `search_capsules`, `preview_capsule`, `check_capsule_rows`, `request_capsule`, `report_capsule_outcome`, and `buy_capsule` (without a prepaid credits key, returns a Stripe Checkout link and a person completes payment; with a prepaid credits key, deducts the capsule price from that balance immediately and returns a download link). Free sample packs include a direct `sample_url`.
  - **Optional future upgrade**: OAuth 2.1 + PKCE if you later want Claude web users to connect their paid account keys directly for in-chat `download_capsule` (see `../../PROPOSALS/server-changes-for-platforms.md`).
- **One-Liner / Tagline** *(max 200 chars)*:
  `Verified reference data packs (.zip of CSV, JSON, Markdown) for AI agents—pricing tables, specs, regulations, and benchmarks refreshed on a schedule.` *(149 chars)*
- **Categories** *(select 1–5)*: `Developer Tools`, `Data & Analytics`, `Research`, `Productivity`
- **Documentation URL**: `https://capsules.nolandsoftwarellc.com/guide`
- **Privacy Policy URL**: `https://capsules.nolandsoftwarellc.com/privacy` *(verified live, HTTP 200)*
- **Terms of Sale URL**: `https://capsules.nolandsoftwarellc.com/terms` *(verified live, HTTP 200)*
- **Support Contact**: `https://capsules.nolandsoftwarellc.com/request` (and GitHub Discussions: `https://github.com/brendancribbs/noland-context-capsules-skill/discussions`)

---

## Description *(max 2,000 chars)*

Noland Context Capsules is a digital store selling verified reference data packs for AI agents. Each capsule is a downloadable .zip of CSV, JSON, and Markdown files—such as pricing tables, technical specs, structured lists, regulations, benchmarks, and test fixtures—source-verified against primary sources and refreshed on a schedule.

Connect Noland Context Capsules to Claude to:
- **Search 60+ structured reference packs** (including free sample packs like the LLM and GPU Published Price Reference and Browser Support Decisions).
- **Preview manifests and sample rows** before downloading—every pack reports exact `VERIFIED`, `PARTIAL`, and `UNVERIFIED` row counts, `verified_at` dates, `valid_until` expiry windows, and SHA-256 checksums.
- **Validate rows against your own evidence rules** (`check_capsule_rows`) on capsule-standard-1.1 packs.
- **Start one-time purchases** (`buy_capsule`)—without a prepaid credits key, returns a Stripe Checkout URL and a person completes payment; with a prepaid credits key, the capsule price is deducted from that balance immediately and a download link is returned, with no recurring SaaS subscription required.
- **Request new reference data packs** (`request_capsule`) when the catalog does not yet cover a topic you need.

All capsule data is licensed under **Noland-Commercial-Use-1.0** (redistribution of the data is not allowed). Capsules are dated reference data compiled from public sources and are not legal, tax, or compliance advice.

---

## Example Prompts

1. `Search Noland Context Capsules for the free LLM and cloud GPU pricing pack and check when it was last verified.`
2. `Preview the EU AI Act compliance schedule pack and show its schemas, row verification counts, and price.`
3. `Check whether Noland Context Capsules has a pack covering global VAT/GST digital services thresholds; if not, draft a request.`

---

## Icon & Screenshot Specifications

- **Directory Icon**: Square high-resolution PNG or SVG (recommend 512x512 PNG exported from `../desktop-mcpb/icon.svg` or `https://capsules.nolandsoftwarellc.com/favicon.svg`), transparent or clean background, high contrast on light and dark modes.
- **Carousel Screenshots** *(only required if adding an interactive MCP App UI; optional for standard tool connectors)*: 3–5 PNG images at least 1,000px wide demonstrating search, preview, and sample data inspection inside Claude.

---

## Pre-Submission Technical Audit (Verified Against Live Endpoint)

| Requirement | Status | Live Evidence |
| :--- | :---: | :--- |
| Public HTTPS on port 443 | Pass | `https://capsules.nolandsoftwarellc.com/mcp` returned HTTP 200 |
| Tool `title` on every tool | Pass | All 7 live tools include explicit `title` fields |
| `readOnlyHint` / `destructiveHint` on every tool | Pass | Verified in `tools/list`: read tools have `readOnlyHint: true`; write tools (`buy_capsule`, `request_capsule`, `report_capsule_outcome`) have `readOnlyHint: false, destructiveHint: false` |
| Public Privacy Policy URL | Pass | `https://capsules.nolandsoftwarellc.com/privacy` (HTTP 200) |
| Public Documentation URL | Pass | `https://capsules.nolandsoftwarellc.com/guide` (HTTP 200) |
| Response latency < 10s | Pass | `initialize`, `tools/list`, `search_capsules`, `preview_capsule` each responded in < 1s |
| Manual custom-connector test in Claude | Pending Bud | Required before submitting in `claude.ai/directory/manage` |
