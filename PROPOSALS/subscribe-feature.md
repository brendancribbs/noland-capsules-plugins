# Proposal: "Subscribe" Feature — Automated Weekly Capsule Refresh Delivery

**Status:** Proposal only (not implemented or deployed)  
**Target Product:** Noland Context Capsules (`https://capsules.nolandsoftwarellc.com`)  
**Goal:** Let a customer's AI agent get notified about—or automatically receive—the newest version of capsules they already bought after each weekly refresh, without violating `Noland-Commercial-Use-1.0` (no redistribution) or requiring manual store visits.

---

## What Already Exists on the Live Store

The store already has strong building blocks we can build on:
1. **Machine-readable changelog feeds**: `GET /changelog.json` (JSON Feed 1.1), `/changelog.xml` (Atom), and `/rss.xml` (RSS) already publish every new version, `capsule_id`, `version`, zip `sha256`, date, and summary (e.g., `live-llm-cloud-gpu-pricing-matrix` v1.0.5 → v1.0.6).
2. **Prepaid Credits & All-Access Pass**: `/v1/credits/*`, `/v1/passes/*`, and `/v1/pass` already support authenticated keys (`Authorization: Bearer ncc_live_...`).
3. **Freshness metadata in every manifest**: Every capsule already ships `version`, `verified_at`, `valid_until`, `recommended_refresh_days`, and `original_sha256`.

---

## Proposed Architecture (3 Complementary Delivery Channels)

Different agent platforms have different runtime capabilities. Supporting three lightweight layers on top of the existing weekly refresh pipeline covers every customer:

### Layer 1: Pull-Based Update Check (Works on Every Agent Platform Immediately)
Add one read-only MCP tool + REST route:
- **REST**: `GET /v1/updates?since=<iso-date>&ids=<id1,id2>` (or authenticated `GET /v1/my/updates` which filters to capsules the customer's key is entitled to).
- **MCP Tool**: `check_capsule_updates` (`readOnlyHint: true`)
  - **Inputs**: `installed: Array<{ id: string; version?: string; sha256?: string }>` (optional; if omitted and authenticated, returns all updated capsules the user owns or has All-Access to).
  - **Outputs**: For each capsule: `status` (`current` | `update_available` | `expired`), `latest_version`, `latest_sha256`, `verified_at`, `valid_until`, `change_summary`, and `entitled_to_download: boolean`.
- **Why this matters**: ChatGPT, Claude, Claude Code, and Antigravity can call `check_capsule_updates` at the start of a session (or via a scheduled automation like `/schedule` / cron) and immediately pull the new version with `download_capsule` if `entitled_to_download: true`.

### Layer 2: Push Webhooks (For Autonomous Agents, CI/CD, and Backend Pipelines)
Let authenticated customers register a webhook URL for capsules they own (or their All-Access Pass):
- **Endpoints**:
  - `POST /v1/subscriptions` — `{ capsule_ids: string[] | ["*"], webhook_url: "https://...", events: ["capsule.refreshed", "capsule.expiring_soon"] }` → returns `subscription_id` and an HMAC `signing_secret` (shown once).
  - `GET /v1/subscriptions` / `DELETE /v1/subscriptions/{id}`
- **Webhook Payload** (signed with `X-Noland-Signature: sha256=<hmac>`):
  ```json
  {
    "event": "capsule.refreshed",
    "capsule_id": "live-llm-cloud-gpu-pricing-matrix",
    "previous_version": "1.0.5",
    "version": "1.0.6",
    "sha256": "5f1eeeaf6e5452fe2254ef45feac515d4d95cb65261d1d322f161560276622d1",
    "verified_at": "2026-12-07",
    "valid_until": "2026-12-14",
    "summary": "Updated from v1.0.5 to v1.0.6: 2,755 rows...",
    "download_url": "https://capsules.nolandsoftwarellc.com/v1/capsules/live-llm-cloud-gpu-pricing-matrix/download"
  }
  ```
- **Security**: Never send raw data or keys in the webhook body; the customer's agent fetches the new `.zip` using its existing `Authorization: Bearer <key>` header and verifies `sha256`.

### Layer 3: Email + Feed Digest + MCP Resource Subscriptions (Low-Friction Human + Agent Loop)
- **Per-capsule Atom/JSON feed filtering**: `GET /changelog.json?ids=id1,id2` (trivial filter on existing `/changelog.json` — zero auth required, easy for any agent or RSS reader to poll weekly).
- **MCP Resources (`resources/list` + `resources/subscribe`)**: Expose `capsule://catalog/updates` as an MCP resource so clients supporting MCP resource subscriptions can be notified when a refresh lands (note: requires stateful SSE or Streamable HTTP session support if pushing live notifications; stateless polling via Layer 1 works everywhere today).
- **Email digest (optional)**: For one-time buyers who entered an email on Stripe Checkout, send a weekly summary only for packs they bought, with a one-click refresh download link (if covered by their pass/refresh window) or a discounted refresh checkout link.

---

## Commercial & Entitlement Design (Protecting One-Time Sales + All-Access)

| Customer Tier | Refresh Entitlement | Behavior on Weekly Refresh |
| :--- | :--- | :--- |
| **Free Sample Packs** | Always free | `check_capsule_updates` + `/changelog.json?ids=...` + direct `/sample` download |
| **Single-Pack One-Time Buyer** | Option A: 30–90 day refresh window included, or paid "Refresh Pass" add-on | Notified of new version + change summary; if within window, auto-downloads; if expired, returns a discounted refresh Stripe Checkout URL |
| **All-Access Pass Holder** | Automatic access to all refreshes while pass is active | Full webhook + `check_capsule_updates` + immediate `download_capsule` with existing key |
| **Prepaid Credits Holder** | Optional opt-in `auto_renew_from_credits: true` with a per-month spend cap | Automatically deducts refresh price from credits balance and delivers download link |

---

## Recommended Phased Rollout

1. **Phase 1 (1–2 days, zero new infra)**: Add `?ids=` filtering to `/changelog.json` and add `check_capsule_updates` tool to `/mcp` + `GET /v1/updates`. Update the Claude Code & Antigravity skills to recommend calling `check_capsule_updates` before trusting cached local packs.
2. **Phase 2 (3–5 days)**: Add `POST/GET/DELETE /v1/subscriptions` with HMAC-signed webhooks triggered at the end of Bud's weekly capsule build/publish job.
3. **Phase 3 (optional)**: Add optional Stripe recurring "Refresh Subscription" or credits auto-refresh cap for single-pack buyers who don't want the full All-Access Pass.
