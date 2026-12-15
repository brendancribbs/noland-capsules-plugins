# Noland Context Capsules — OpenAI Codex Plugin

## Set up proactive checks

Connect the client to the Streamable HTTP MCP endpoint `https://capsules.nolandsoftwarellc.com/mcp`. The separate `/mcp/readonly` endpoint supports catalog lookup only. Confirm that `tools/list` contains `preflight_project`. Until it does, use `check_traps` and a wiring search.

After installation, open a terminal in the target project. Run `node /absolute/path/to/plugin/scripts/onboard.mjs` with Node 22+. Choose Codex, Claude, Gemini, Cursor or Copilot. Review the path and exact block. Only typing `APPLY` authorizes a write. The wizard never scans source or sends data. It edits one project file. Run it again to change mode. To remove the rule, delete the marked block. Start a fresh session after changing rules.

- **Automatic (recommended)** checks relevant integrations before and after coding and looks up reference data.
- **Balanced** covers auth, billing, migrations, webhooks, queues, isolation, dependency changes and pricing or limits.
- **Manual** requires an explicit request. Remove conflicting independent rules if necessary. Client policies and model decisions still govern activation.

The three task skills cover planned changes, verification of completed integrations, and verified pricing or limits. All 42 release contracts are listed in `wiring-index.md`. Use public package names and optional versions only, plus a short generic intent. Never upload a manifest or code. No lifecycle hooks or install-time edits. For clients without skill loading, use generated project rules.

Ask for a verification receipt to see actual evidence. The local formatter in `scripts/receipt.mjs` accepts checked dependencies, applied contracts, findings and executed integration checks. It suppresses trivial or empty reports. Paid upgrades require explicit approval and a person completing Stripe Checkout. The automatic workflow never calls purchasing or reporting tools.


Native plugin bundle for **OpenAI Codex** (desktop app, IDE extension, and CLI).

## Option 1: Install Right Now via Codex Plugin Marketplace (No Review Wait)

This repository includes `.agents/plugins/marketplace.json`, so any Codex user can install the plugin today without copying JSON:

```bash
codex plugin marketplace add brendancribbs/noland-capsules-plugins
codex plugin add noland-context-capsules@noland-software-plugins
```

Or connect the MCP endpoint directly via CLI:
```bash
codex mcp add noland-context-capsules --url https://capsules.nolandsoftwarellc.com/mcp
```

## Option 2: Submit to OpenAI’s Official Plugins Directory (Plugins Tab)

1. Use the pre-built archive `codex/noland-context-capsules-codex-plugin.zip` (it contains `plugin.json`, `.mcp.json`, `skills/`, `assets/logo.svg`, and `README.md` at the ZIP root).
2. In the Codex / ChatGPT desktop app (or OpenAI developer dashboard), open the **Plugins** tab → **Upload plugin** and upload `noland-context-capsules-codex-plugin.zip`.
3. Complete OpenAI's domain verification (`GET https://capsules.nolandsoftwarellc.com/.well-known/openai-apps-challenge` via `OPENAI_APPS_CHALLENGE_TOKEN` on the store server) if prompted, then submit for review.
   - *Note:* If OpenAI's public directory review asks for the read-only, commerce-free endpoint under Guideline 5.1, change `url` in `codex/plugin/.mcp.json` from `/mcp` to `https://capsules.nolandsoftwarellc.com/mcp/readonly` and re-zip.
