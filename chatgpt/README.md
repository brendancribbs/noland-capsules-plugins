# Noland Context Capsules — ChatGPT App (OpenAI App Directory)

Connect ChatGPT natively to **Noland Context Capsules** ([capsules.nolandsoftwarellc.com](https://capsules.nolandsoftwarellc.com)) so ChatGPT users can install it from the ChatGPT Apps directory with one click.

## Recommended Production Connection (Zero Extra Hosting)

Point ChatGPT directly at our live, OpenAI Guideline 5.1–compliant read-only MCP endpoint:

- **MCP Endpoint:** `https://capsules.nolandsoftwarellc.com/mcp/readonly`
- **Transport:** Stateless Streamable HTTP (`POST`, JSON-RPC 2.0)
- **Authentication:** None required (public read-only catalog search, manifest/schema preview, and free sample `.zip` links)
- **Tools Exposed:** `search_capsules`, `preview_capsule`, `download_free_sample` (all `readOnlyHint: true`, sanitized of commerce/checkout text)
- **Origin Allowlist & Domain Verification:** Allows `https://chatgpt.com`, `https://chat.openai.com`, and `https://platform.openai.com`, and serves `GET /.well-known/openai-apps-challenge` when `OPENAI_APPS_CHALLENGE_TOKEN` is set on the store server.

## Testing Immediately in ChatGPT (Developer Mode)

1. In ChatGPT, go to **Settings → Apps & Connectors → Advanced settings** and enable **Developer Mode**.
2. Click **Create / Add App** (or **New Connector**).
3. Enter:
   - **Name:** `Noland Context Capsules`
   - **MCP Server URL:** `https://capsules.nolandsoftwarellc.com/mcp/readonly`
   - **Authentication:** `No authentication`
4. Save and test with:
   > *"Search Noland Context Capsules for free sample reference datasets and preview `live-llm-cloud-gpu-pricing-matrix`."*

## Submitting to the Public ChatGPT App Directory

See [`LISTING.md`](./LISTING.md) for all ready-to-paste portal fields, tool annotation justifications, positive/negative test cases, and domain verification steps at `https://platform.openai.com/apps-manage`.

---

## Optional: Local Apps SDK Widget Wrapper (`src/`)

This folder also includes an optional TypeScript `@modelcontextprotocol/sdk` wrapper (`src/server.ts`) if you ever want to host a custom interactive HTML card widget (`text/html+skybridge`). Note that submitting directly to `https://capsules.nolandsoftwarellc.com/mcp/readonly` requires **zero** extra server hosting and already satisfies Guideline 5.1.
