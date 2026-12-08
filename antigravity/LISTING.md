# Google Antigravity Plugin Marketplace Listing — Noland Context Capsules

> Official Google Antigravity documentation referenced:
> - Antigravity Plugins & Marketplace docs: `https://antigravity.google/docs/plugins` and `https://antigravity.google/docs/build-plugins`
> - Antigravity Customization System & Plugin Schema (`plugin.json`, `mcp_config.json`, `skills/*/SKILL.md`, `rules/AGENTS.md`)

---

## What Format Antigravity Supports

Google Antigravity supports a native **Plugin bundle** format (`plugin.json` + optional `mcp_config.json`, `skills/`, `rules/AGENTS.md`, `agents/`, `hooks.json`, `assets/logo.svg`, and `README.md`). Users can install plugins in one click from the **Antigravity Plugin Marketplace** (in the desktop app / IDE Customizations → Marketplace tab), via the Antigravity CLI (`agy plugin install <plugin>@antigravity-plugins-partners` or `agy plugin install https://github.com/<owner>/<repo>`), or locally by placing the folder under `~/.gemini/config/plugins/` (global) or `.agents/plugins/` (workspace).

For remote servers, Antigravity's `mcp_config.json` uses Streamable HTTP via `"url": "https://..."` (legacy SSE is not supported).

---

## Marketplace Listing Metadata

- **Plugin ID (`name`)**: `noland-context-capsules` *(lowercase kebab-case, globally unique)*
- **Display Name (`displayName`)**: `Noland Context Capsules`
- **Version**: `1.0.0`
- **Author**: `Noland Software LLC` (`https://capsules.nolandsoftwarellc.com`)
- **Homepage**: `https://capsules.nolandsoftwarellc.com`
- **Repository**: `https://github.com/brendancribbs/noland-context-capsules-skill` *(or the new plugins repo once published)*
- **Privacy Policy URL**: `https://capsules.nolandsoftwarellc.com/privacy` *(verified live, HTTP 200)*
- **Terms of Sale URL**: `https://capsules.nolandsoftwarellc.com/terms` *(verified live, HTTP 200)*
- **Support**: `https://capsules.nolandsoftwarellc.com/request` / `https://github.com/brendancribbs/noland-context-capsules-skill/discussions`

### Short Description *(used in `plugin.json` and Marketplace search)*
`Search, preview, and use verified reference data packs (.zip of CSV, JSON, and Markdown files) from Noland Context Capsules — pricing tables, specs, lists, regulations, and benchmarks refreshed on a schedule.`

### Long Description
Noland Context Capsules is a digital store selling verified reference data packs for AI agents. Each capsule is a downloadable `.zip` of CSV, JSON, and Markdown files (pricing tables, specs, lists, regulations, benchmarks, and similar), source-verified against primary sources and refreshed on a schedule.

This Antigravity plugin bundles:
- A zero-setup remote connection to the Noland Context Capsules catalog (60+ packs, including free samples such as the LLM and GPU Published Price Reference).
- An on-demand agent skill that checks Noland Context Capsules before running ad-hoc web research, validates SHA-256 checksums and `valid_until` dates, and respects `VERIFIED`/`PARTIAL`/`UNVERIFIED` row evidence.
- A lightweight rule that prevents coercing `UNKNOWN`/`UNVERIFIED` cells and ensures paid Stripe Checkout purchases always require explicit user approval.

Data license: **Noland-Commercial-Use-1.0** (redistribution of capsule data is not allowed). Capsules are dated reference data compiled from public sources and are not legal, tax, or compliance advice.

---

## Suggested Starter Prompts *(exactly 3 for Antigravity UI cards)*

1. `Search Noland Context Capsules for the free LLM and cloud GPU pricing pack and check its freshness dates`
2. `Preview the EU AI Act compliance schedule pack and summarize its schemas and verification counts`
3. `Find verified reference data packs for browser support or cloud quotas before running web research`

---

## Icon & Visual Asset Specifications

- **Logo (`assets/logo.svg`)**: Square asset, at least **128x128**, transparent background, high contrast on both light and dark themes, with roughly **10% empty margin** baked in (Antigravity's card frame adds no padding and center-crops non-square images).
- **Supported formats**: `.svg`, `.png`, `.jpg`, `.jpeg`, `.webp` via relative path inside the plugin directory (`"logo": "assets/logo.svg"`). External URLs and absolute paths are silently rejected.
- **Included asset**: [`plugin/assets/logo.svg`](./plugin/assets/logo.svg) meets all requirements above.

---

## Pre-Submission Validation

Before submitting via the official Antigravity Marketplace partner intake form (linked from `https://antigravity.google/docs/build-plugins`), run:

```bash
agy plugin validate --strict ./antigravity/plugin
```

Ensure zero errors and zero warnings on all Antigravity manifest files.
