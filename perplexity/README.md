# Noland Context Capsules — Perplexity Remote MCP Connector

Connect **Perplexity** (Web, Mac App, and Agent API) directly to **Noland Context Capsules** over stateless Streamable HTTP MCP.

## Option 1: Add Right Now in Perplexity (Self-Serve Custom Connector)

1. Open **Perplexity** → **Settings → Connectors** (or **Plugins → Add custom → Add MCP connector → Remote**).
2. Enter:
   - **Name:** `Noland Context Capsules`
   - **MCP Server URL:** `https://capsules.nolandsoftwarellc.com/mcp`
   - **Transport:** `Streamable HTTP`
   - **Authentication:** `None` *(or `API Key` if you already hold an `ncc_` credits key or `ncp_` All Access pass token)*
3. Click **Add** and test with:
   - *"Search Noland Context Capsules for cloud GPU and model rate reference datasets and check their freshness dates."*
   - *"Preview `live-llm-cloud-gpu-pricing-matrix` and summarize its files, verified row counts, and `valid_until` date."*
   - *"Run a `check_traps` check for the Anthropic SDK before I write code."*

## Option 2: Perplexity Agent API (Project Connectors)

1. Open your **Project Connectors** page in the Perplexity API Console.
2. Click **Add custom connector**, set **URL** to `https://capsules.nolandsoftwarellc.com/mcp`, **Transport** to `Streamable HTTP`, and **Auth** to `None` (or `API Key`).
3. Use the generated `connector_...` ID in Agent API requests.

## Option 3: Submit for Perplexity’s Official Connectors Catalog

See [`PROPOSAL.md`](./PROPOSAL.md) for ready-to-paste copy for Perplexity’s **Submit a Connector Proposal** form (in the Perplexity Help Center) and direct outreach to `connectors@perplexity.ai`.
