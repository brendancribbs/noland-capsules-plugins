# Noland Context Capsules 2.0

## Set up proactive checks

Connect the client to the Streamable HTTP MCP endpoint `https://capsules.nolandsoftwarellc.com/mcp`. The separate `/mcp/readonly` endpoint supports catalog lookup only. Confirm that `tools/list` contains `preflight_project`. Until it does, use `check_traps` and a wiring search.

After installation, open a terminal in the target project. Run `node /absolute/path/to/plugin/scripts/onboard.mjs` with Node 22+. Choose Codex, Claude, Gemini, Cursor or Copilot. Review the path and exact block. Only typing `APPLY` authorizes a write. The wizard never scans source or sends data. It edits one project file. Run it again to change mode. To remove the rule, delete the marked block. Start a fresh session after changing rules.

- **Automatic (recommended)** checks relevant integrations before and after coding and looks up reference data.
- **Balanced** covers auth, billing, migrations, webhooks, queues, isolation, dependency changes and pricing or limits.
- **Manual** requires an explicit request. Remove conflicting independent rules if necessary. Client policies and model decisions still govern activation.

The three task skills cover planned changes, verification of completed integrations, and verified pricing or limits. All 42 release contracts are listed in `wiring-index.md`. Use public package names and optional versions only, plus a short generic intent. Never upload a manifest or code. No lifecycle hooks or install-time edits. For clients without skill loading, use generated project rules.

Ask for a verification receipt to see actual evidence. The local formatter in `scripts/receipt.mjs` accepts checked dependencies, applied contracts, findings and executed integration checks. It suppresses trivial or empty reports. Paid upgrades require explicit approval and a person completing Stripe Checkout. The automatic workflow never calls purchasing or reporting tools.

[Privacy](https://capsules.nolandsoftwarellc.com/privacy) · [Terms](https://capsules.nolandsoftwarellc.com/terms) · [Rules](https://capsules.nolandsoftwarellc.com/rules)

Reference data only. Respect Noland-Commercial-Use-1.0 and do not redistribute licensed datasets.
