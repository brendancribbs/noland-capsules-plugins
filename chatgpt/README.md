# Noland Context Capsules — ChatGPT App (OpenAI Apps SDK)

This package connects ChatGPT to **Noland Context Capsules** ([capsules.nolandsoftwarellc.com](https://capsules.nolandsoftwarellc.com)), a digital store selling verified reference data packs for AI agents. Each capsule is a downloadable `.zip` of CSV, JSON, and Markdown files (pricing tables, specs, lists, regulations, benchmarks, and similar), source-verified and refreshed on a schedule.

It wraps the existing hosted engine (`https://capsules.nolandsoftwarellc.com/mcp`) using the official `@modelcontextprotocol/sdk` in TypeScript, adding a ChatGPT Apps SDK interactive card widget (`text/html+skybridge`) and the `/.well-known/openai-apps-challenge` domain verification route.

## Official Docs Referenced

- OpenAI Apps SDK & ChatGPT App Directory: `https://developers.openai.com/apps-sdk`
- Model Context Protocol TypeScript SDK: `https://github.com/modelcontextprotocol/typescript-sdk`

## Architecture & Auth

- **Shared Engine**: Proxies tool calls over stateless Streamable HTTP to `https://capsules.nolandsoftwarellc.com/mcp`.
- **No Bundled Keys**: Never ships or hardcodes any API key. End users can use free catalog search/preview/checkout links keyless, or pass their own Noland Context Capsules key via `Authorization: Bearer <key>` (or `X-Api-Key: <key>`).
- **Payments**: Paid packs create a Stripe Checkout URL via `buy_capsule`; a human always completes checkout.

## Local Build & Live Test

Prerequisites: Node.js 18+.

```bash
cd chatgpt
npm install
npm run build
```

### Run the Live Endpoint Test

Set `NOLAND_CAPSULES_OWNER_KEY` in your shell environment (never commit or log it), then run:

```bash
npm run test:live
```

This verifies:
1. `search_capsules` finds `live-llm-cloud-gpu-pricing-matrix`.
2. `preview_capsule` returns the manifest, freshness dates, and `Noland-Commercial-Use-1.0` license.
3. `download_capsule` lists files in the archive and reads `data/gpu_prices.csv`.

### Run the Local Apps SDK Server

```bash
# Optional: set your OpenAI domain challenge token when deploying
# export OPENAI_APPS_CHALLENGE_TOKEN="your-challenge-token"
npm start
```

The server listens on `http://localhost:8787/mcp` (override with `PORT`).

## Installing in ChatGPT (Developer Mode Testing)

1. Expose your running server over HTTPS (for local testing, use a tunnel such as Cloudflare Tunnel or ngrok; for production, deploy behind HTTPS).
   - *Alternative (direct connection without the custom widget)*: Connect ChatGPT Developer Mode directly to `https://capsules.nolandsoftwarellc.com/mcp`.
2. In ChatGPT, enable **Developer Mode** under **Settings → Apps & Connectors → Advanced settings**.
3. Click **Create App / Add Custom Connector**, enter your HTTPS `/mcp` URL, and save.
4. Test with:
   > *"Search Noland Context Capsules for the free LLM and cloud GPU pricing pack and preview its freshness dates."*

## Submitting to the ChatGPT App Directory

See [`LISTING.md`](./LISTING.md) for ready-to-paste metadata, descriptions, starter prompts, and asset specs, and [`../PROPOSALS/server-changes-for-platforms.md`](../PROPOSALS/server-changes-for-platforms.md) for the `/.well-known/openai-apps-challenge` domain verification route.
