# ChatGPT App Directory Listing — Noland Context Capsules

> Official OpenAI documentation referenced:
> - OpenAI Apps SDK & App Directory submission portal: `https://platform.openai.com/apps-manage` and `https://developers.openai.com/apps-sdk`
> - Domain verification challenge: `GET /.well-known/openai-apps-challenge` (`text/plain`)
> - **Guideline 5.1 Compliance:** Connects to the dedicated read-only, commerce-free endpoint `https://capsules.nolandsoftwarellc.com/mcp/readonly` (search, manifest/schema preview, and free sample archives only—no checkout, payment links, or upsell text).

---

## Connection & Directory Metadata

- **MCP Server URL:** `https://capsules.nolandsoftwarellc.com/mcp/readonly` *(Stateless Streamable HTTP, no authentication required)*
- **Authentication:** None (public read-only reference catalog & free sample packs)
- **Package Name** *(max 64 chars)*: `noland-context-capsules`
- **Display Name** *(max 30 chars)*: `Noland Context Capsules` *(23 chars)*
- **Short Description / Subtitle** *(max 30 chars)*: `Verified data packs for AI` *(26 chars)*
- **Developer Name** *(max 80 chars)*: `Noland Software LLC`
- **Category:** Developer Tools / Productivity / Reference
- **Website:** `https://capsules.nolandsoftwarellc.com`
- **Support Contact:** `support@nolandsoftwarellc.com` / `https://capsules.nolandsoftwarellc.com/request`
- **Privacy Policy URL:** `https://capsules.nolandsoftwarellc.com/privacy` *(verified live, HTTP 200)*
- **Terms of Service URL:** `https://capsules.nolandsoftwarellc.com/terms` *(verified live, HTTP 200)*

---

## Long Description *(Guideline 5.1 safe — zero checkout/upsell wording)*

Noland Context Capsules provides dated, source-checked reference datasets packaged as checksummed `.zip` archives of CSV, JSON, and Markdown files—covering published AI model and cloud GPU rates, technical specifications, browser compatibility baselines, compliance schedules, and structured test fixtures.

Use this app inside ChatGPT to:
- **Search the catalog** of 60+ structured reference datasets by keyword, tag, or free-sample filter.
- **Inspect manifests and schemas**—review `verified_at` dates, `valid_until` freshness windows, primary-source provenance, file schemas, SHA-256 checksums, and sample rows.
- **Fetch free sample archives** directly via verified `sample_url` links with SHA-256 checksums (including the LLM and GPU Published Price Reference, Browser Support Decisions, and Anthropic API Migration Traps free packs).

All datasets are dated reference data compiled from public sources and are not legal, tax, or compliance advice.

---

## Starter Prompts *(3 prompts, single line, max 128 chars each)*

1. `Search Noland Context Capsules for free sample reference datasets and list their freshness dates.`
2. `Preview the live-llm-cloud-gpu-pricing-matrix capsule and summarize its files, columns, and valid_until date.`
3. `Get the free sample download link and SHA-256 checksum for browser-support-decisions.`

---

## Tool Annotation Justifications *(for OpenAI Portal Review)*

Every tool on `/mcp/readonly` declares `{ "readOnlyHint": true, "destructiveHint": false, "openWorldHint": false }`:

- **`search_capsules`**: Read-only search over Noland Context Capsules' own structured catalog. Never modifies state and never queries external third-party systems.
- **`preview_capsule`**: Read-only lookup returning a single dataset's manifest metadata, file schemas, provenance, freshness dates, and 5 sample rows. Never modifies state.
- **`download_free_sample`**: Read-only lookup returning the public `.zip` download URL, SHA-256 checksum, and byte size for free sample datasets only. Refuses non-sample IDs with a plain error message.

---

## Reviewer Test Cases *(Positive & Negative)*

### Positive Test Cases
1. **Catalog search:** *"Search Noland Context Capsules for free samples."* → Calls `search_capsules` (`free_only: true`) and returns free sample datasets including `live-llm-cloud-gpu-pricing-matrix`, `browser-support-decisions`, and `anthropic-api-2026-10-21-migration-traps`.
2. **Manifest & schema preview:** *"Preview `live-llm-cloud-gpu-pricing-matrix` and show its verified_at, valid_until, and CSV files."* → Calls `preview_capsule` and returns manifest metadata, file schemas, and sample rows with zero commerce wording.
3. **Free sample link & checksum:** *"Get the free sample zip URL and SHA-256 checksum for `browser-support-decisions`."* → Calls `download_free_sample` and returns a working HTTPS `/sample` URL and matching SHA-256 checksum.

### Negative Test Cases
1. **Invalid capsule ID:** *"Preview capsule `../etc/passwd`."* → Calls `preview_capsule` and returns a clean validation error (`id must be a capsule id...`).
2. **Non-existent search query:** *"Search Noland Context Capsules for `quantum knitting`."* → Calls `search_capsules` and returns `count: 0` with `"Nothing matched."`.
3. **Non-sample download request:** *"Download free sample for `us-saas-digital-sales-tax-nexus`."* → Calls `download_free_sample` and returns `"No free sample is available for this id."` with zero upsell or checkout links.

---

## Domain Verification Setup

1. Open `https://platform.openai.com/apps-manage` and create a new App pointing to `https://capsules.nolandsoftwarellc.com/mcp/readonly`.
2. Copy the domain verification token OpenAI issues for `capsules.nolandsoftwarellc.com`.
3. Set `OPENAI_APPS_CHALLENGE_TOKEN=<token>` on the production server so `GET https://capsules.nolandsoftwarellc.com/.well-known/openai-apps-challenge` returns `200 text/plain` with the exact token.
4. Click **Verify** in OpenAI's portal, upload the square icon (`antigravity/plugin/assets/logo.svg` or a 512x512 PNG export), paste the metadata/test cases above, and submit for review.
