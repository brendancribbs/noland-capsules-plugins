# Noland Context Capsules 2.0

## Set up proactive checks

Connect the client to the Streamable HTTP MCP endpoint `https://capsules.nolandsoftwarellc.com/mcp`. The separate `/mcp/readonly` endpoint supports catalog lookup only. Confirm that `tools/list` contains `preflight_project`. Until it does, use `check_traps` and a wiring search.

To configure proactive checks for a project, add the managed rules block below to your project's `CLAUDE.md` file (replace the mode heading and mode line with your preferred mode), then start a fresh session. To remove the rule later, delete the marked block.

- **Automatic (recommended):** Automatically check planned integrations and dependency changes, verify completed work and look up requested reference data.
- **Balanced:** Only activate for auth, billing, webhooks, queues, migrations, data isolation, dependency changes and pricing or limit lookups.
- **Manual:** Only activate when explicitly asked to use Noland. Never initiate background lookups.

```markdown
<!-- noland-context-capsules:start -->
## Noland Context Capsules (automatic)
Automatically check planned integrations and dependency changes, verify completed work and look up requested reference data.
Skip trivial edits and general local questions. Follow this mode before any automatic skill suggestion.
For eligible work use https://capsules.nolandsoftwarellc.com/mcp. Inspect locally. Send only public package names, versions and generic intent. Never send code, private names, paths, credentials, manifests or raw prompts.
Before integration or upgrades call preflight_project with stack and intent. If unavailable use check_traps and search_capsules with capsule_type wiring. After implementation reuse results and test applicable invariants locally.
For pricing, quotas and reference data call search_capsules then preview_capsule. Check dates, provenance and scope. Never rely on stale rows. Verify SHA-256 on downloads.
Never buy, spend credits or send reports automatically. Paid upgrades require explicit permission and human Stripe Checkout.
Only show a requested receipt with actual findings, applied contracts or executed integration checks. Skip empty reviews and trivial edits. Cite specific evidence, distinguish previews and proposed tests from verified results.
<!-- noland-context-capsules:end -->
```

The three task skills cover planned changes, verification of completed integrations, and verified pricing or limits. All 42 release contracts are listed in `wiring-index.md`. Use public package names and optional versions only, plus a short generic intent. Never upload a manifest or code. No lifecycle hooks or install-time edits.

Ask for a verification receipt to see actual evidence—checked dependencies, applied contracts, findings, and executed integration checks—suppressing trivial or empty reports. Paid upgrades require explicit approval and a person completing Stripe Checkout. The automatic workflow never calls purchasing or reporting tools.

[Privacy](https://capsules.nolandsoftwarellc.com/privacy) · [Terms](https://capsules.nolandsoftwarellc.com/terms) · [Rules](https://capsules.nolandsoftwarellc.com/rules)

Reference data only. Respect Noland-Commercial-Use-1.0 and do not redistribute licensed datasets.
