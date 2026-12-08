# ChatGPT App Directory Listing — Noland Context Capsules

> Official OpenAI documentation referenced:
> - OpenAI Apps SDK & App Directory submission docs: `https://developers.openai.com/apps-sdk` (and Apps SDK deployment / submission guidelines)
> - Domain verification challenge: `GET /.well-known/openai-apps-challenge` (`text/plain`)

---

## Directory Metadata

- **Package Name** *(max 64 chars, ASCII alphanumeric/hyphen/underscore)*: `noland-context-capsules`
- **Display Name** *(max 30 chars)*: `Noland Context Capsules` *(23 chars)*
- **Short Description / Subtitle** *(max 30 chars)*: `Verified data packs for AI` *(26 chars)*
- **Developer Name** *(max 80 chars)*: `Noland Software LLC`
- **Version**: `1.0.0`
- **Website**: `https://capsules.nolandsoftwarellc.com`
- **Support Contact**: `https://capsules.nolandsoftwarellc.com/request` (and GitHub Discussions: `https://github.com/brendancribbs/noland-context-capsules-skill/discussions`)
- **Privacy Policy URL**: `https://capsules.nolandsoftwarellc.com/privacy` *(verified live, HTTP 200)*
- **Terms of Service URL**: `https://capsules.nolandsoftwarellc.com/terms` *(verified live, HTTP 200)*
- **Refund Policy URL**: `https://capsules.nolandsoftwarellc.com/refunds` *(verified live, HTTP 200)*
- **Capsule Data License**: `Noland-Commercial-Use-1.0` (redistribution of capsule data is not allowed)

---

## Long Description *(max 4,000 chars)*

Noland Context Capsules is a digital store selling verified reference data packs for AI agents. Each capsule is a downloadable .zip of CSV, JSON, and Markdown files—covering pricing tables, technical specs, structured lists, regulations, benchmarks, and test fixtures—source-verified against primary documentation and refreshed on a schedule.

Use this app inside ChatGPT to:
- **Search the catalog** of 60+ structured reference data packs (including free sample packs such as the LLM and GPU Published Price Reference).
- **Preview manifests before downloading**—inspect exact row verification counts (`VERIFIED`, `PARTIAL`, `UNVERIFIED`), source provenance, SHA-256 checksums, `verified_at` dates, and `valid_until` freshness windows.
- **Inspect pack files** directly (CSV, JSON, and Markdown) when using your own Noland Context Capsules key, or download free sample packs without paying.
- **Start one-time purchases** for paid packs via Stripe Checkout (a human always completes payment; no subscription required).
- **Request missing reference packs** when the catalog does not yet cover a topic you need.

Every capsule is licensed under **Noland-Commercial-Use-1.0** (internal and commercial use in your workflows and agents is permitted; redistribution of the underlying data is not allowed). Capsules are dated reference data compiled from public sources and are not legal, tax, or compliance advice.

---

## Starter Prompts *(up to 3, single line, max 128 chars each)*

1. `Search Noland Context Capsules for the free LLM and cloud GPU pricing pack and preview its freshness dates.` *(107 chars)*
2. `Find verified reference data packs for EU AI Act compliance schedules or global VAT/GST digital thresholds.` *(107 chars)*
3. `Preview the browser support decisions free sample pack and summarize what tables are included.` *(94 chars)*

---

## Icon & Screenshot Specifications

- **App Icon**: Square PNG or SVG (64x64 minimum for standard configuration; recommend supplying a crisp 512x512 PNG + SVG derived from `https://capsules.nolandsoftwarellc.com/favicon.svg` / `/favicon.png`, which is currently 256x256). High contrast on both light and dark themes, no misleading badges.
- **Screenshots / Demo Visuals** *(for manual review & directory page)*:
  1. **Search Results Card View**: ChatGPT conversation running Starter Prompt #1 showing the rendered capsule card widget with `Free sample` badge, `verified_at`, and `valid_until` dates.
  2. **Pack Preview & Provenance**: Calling `preview_capsule` on `live-llm-cloud-gpu-pricing-matrix` displaying row verification counts (`VERIFIED` / `PARTIAL` / `UNVERIFIED`), SHA-256 checksum, and `Noland-Commercial-Use-1.0` license.
  3. **Reading Verified Pricing Data**: Reading `data/gpu_prices.csv` rows from the free pack to compare published cloud GPU rates without scraping vendor pages.

---

## Reviewer Test Notes

- **Keyless testing**: `search_capsules`, `preview_capsule`, `check_capsule_rows`, `request_capsule`, and `buy_capsule` (which returns a Stripe Checkout link without charging) all work without authentication. Free sample packs include a direct `sample_url` in `preview_capsule`.
- **Authenticated testing**: Provide a dedicated reviewer test key (NOT the owner key) via `Authorization: Bearer <key>` if OpenAI reviewers test `download_capsule` file reads.
- **Domain Verification**: Requires serving `GET /.well-known/openai-apps-challenge` on the submitted HTTPS host (see `../PROPOSALS/server-changes-for-platforms.md`).
