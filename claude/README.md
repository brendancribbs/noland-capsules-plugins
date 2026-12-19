# Noland Context Capsules — Anthropic Claude Packages

## Set up proactive checks

Connect the client to the Streamable HTTP MCP endpoint `https://capsules.nolandsoftwarellc.com/mcp`. The separate `/mcp/readonly` endpoint supports catalog lookup only. Confirm that `tools/list` contains `preflight_project`. Until it does, use `check_traps` and a wiring search.

After installation, either paste the managed `CLAUDE.md` rules block shown in `claude-code-plugin/README.md`, or (from a checkout of this repository) run `node scripts/onboard.mjs` with Node 22+. Choose Codex, Claude, Gemini, Cursor or Copilot. Review the path and exact block. Only typing `APPLY` authorizes a write. The wizard never scans source or sends data. It edits one project file. Run it again to change mode. To remove the rule, delete the marked block. Start a fresh session after changing rules.

- **Automatic (recommended)** checks relevant integrations before and after coding and looks up reference data.
- **Balanced** covers auth, billing, migrations, webhooks, queues, isolation, dependency changes and pricing or limits.
- **Manual** requires an explicit request. Remove conflicting independent rules if necessary. Client policies and model decisions still govern activation.

The three task skills cover planned changes, verification of completed integrations, and verified pricing or limits. All 42 release contracts are listed in `wiring-index.md`. Use public package names and optional versions only, plus a short generic intent. Never upload a manifest or code. No lifecycle hooks or install-time edits. For clients without skill loading, use generated project rules.

Ask for a verification receipt to see actual evidence. When working from a checkout of this repository, the local formatter in root `scripts/receipt.mjs` accepts checked dependencies, applied contracts, findings and executed integration checks. It suppresses trivial or empty reports. Paid upgrades require explicit approval and a person completing Stripe Checkout. The automatic workflow never calls purchasing or reporting tools.


This folder contains three distribution packages for Anthropic's Claude ecosystem, all backed by the same live engine (`https://capsules.nolandsoftwarellc.com/mcp`):

1. **[`remote-connector/`](./remote-connector/LISTING.md)** — Ready-to-submit listing copy and pre-submission audit for the **Claude Connectors Directory** (`claude.ai/directory/manage`).
2. **[`desktop-mcpb/`](./desktop-mcpb/)** — A one-click **Claude Desktop Extension (`.mcpb`, manifest v0.3)** built in TypeScript. Useful because Claude Desktop's remote connectors require OAuth 2.0, whereas `.mcpb` lets users optionally enter their personal Noland Context Capsules key in Claude Desktop's native secure keychain UI (`user_config`) while also working keyless for free packs.
3. **[`claude-code-plugin/`](./claude-code-plugin/)** — A **Claude Code plugin** (`.claude-plugin/plugin.json`, `marketplace.json`, `.mcp.json`, plus `skills/*/SKILL.md`) with dedicated integration, verification and pricing skills.

## Official Docs Referenced

- Claude Connectors Directory portal: `https://claude.ai/directory/manage`
- Claude Connectors Directory requirements: `https://support.claude.com`
- MCP Bundle (`.mcpb`) manifest v0.3 specification: `https://github.com/modelcontextprotocol/mcpb` (`MANIFEST.md`)
- Claude Code Plugins & Marketplaces: `https://code.claude.com/docs/en/plugins`

---

## 1. Install & Test: Claude Remote Connector (claude.ai & Claude Desktop)

1. In Claude (Pro, Max, Team, or Enterprise), go to **Settings → Connectors → Add custom connector**.
2. Enter:
   - **Name**: `Noland Context Capsules`
   - **Remote URL**: `https://capsules.nolandsoftwarellc.com/mcp`
3. Start a conversation and test:
   > *"Search Noland Context Capsules for the free LLM and cloud GPU pricing pack and preview its manifest."*
4. When ready to submit to the public directory, open `https://claude.ai/directory/manage`, choose **Submit new → MCP connector**, and paste the listing fields from [`remote-connector/LISTING.md`](./remote-connector/LISTING.md).

---

## 2. Build, Pack, Install & Test: Claude Desktop Extension (`.mcpb`)

### Build and Package `.mcpb`

```bash
cd claude/desktop-mcpb
npm install
npm run pack:mcpb
```

This compiles `src/index.ts` to `dist/index.js` and produces `dist/noland-context-capsules.mcpb`.

### Test Against the Live Endpoint

Set `NOLAND_CAPSULES_OWNER_KEY` in your shell environment (never log or commit it), then run:

```bash
npm run test:live
```

This spawns the compiled stdio bridge with your key in `NOLAND_CAPSULES_API_KEY` and verifies `initialize`, `search_capsules`, `preview_capsule`, and `download_capsule` (listing files + reading `data/gpu_prices.csv`).

### Install in Claude Desktop

1. Double-click `dist/noland-context-capsules.mcpb` (or drag it into **Claude Desktop → Settings → Extensions**).
2. Click **Install**.
3. Leave **Noland Context Capsules Key** blank for keyless free-sample browsing, or paste your personal key from `https://capsules.nolandsoftwarellc.com/credits` (stored encrypted in your OS keychain).

---

## 3. Install & Test: Claude Code Plugin

### Local Testing (Before Publishing)

```bash
claude --plugin-dir ./claude/claude-code-plugin
```

Or add it as a local marketplace inside Claude Code:

```text
/plugin marketplace add ./claude/claude-code-plugin
/plugin install noland-context-capsules@noland-software-plugins
```

### Optional User Key Configuration

To enable `download_capsule` and prepaid credits in Claude Code, set your own key in your shell environment before starting Claude Code (never commit keys):

```bash
export NOLAND_CAPSULES_API_KEY="ncc_live_..."
```

If `NOLAND_CAPSULES_API_KEY` is not set, remove the `headers` block in `.mcp.json` (or use the keyless endpoint directly) so public catalog search, previews, and free sample downloads work without an account.

### Verify in Claude Code

Ask Claude Code:
> *"Check Noland Context Capsules for the free LLM and cloud GPU pricing pack, preview its freshness window, and inspect `data/gpu_prices.csv`."*
