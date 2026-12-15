# Blind integration routing benchmark

20 synthetic tasks, one independent local model (Ollama gemma4:12b, model ID 6114515d63c1), temperature 0, seed 17. No private project prompt or source is sent to the model. Use Node 22+ and Ollama on loopback. Read the script first. It loads the chosen storefront test harness with mock payments and a temporary database. It reads local catalog manifests and includes the test harness's two fictional trap fixtures. It never contacts the public storefront or runs purchases.

Run from the plugin repository with a local checkout of each storefront version and its installed development dependencies. Base plugin commit 737bddf pairs with storefront bdad5b3. Use separate directories or git archives for both snapshots. Use the v2 runner for both.

```sh
node benchmark/run.mjs ../store-v1 ../plugin-v1/codex/plugin benchmark/baseline.json
node benchmark/run.mjs ../store-v2 ./codex/plugin benchmark/updated.json
node benchmark/score.mjs
```

Each row of prompts.json contains task text, a synthetic public stack, generic intent and expected evidence keyword. Controls contain only task text. The first decision sees only task text and skill names. The next sees the selected skill, task and available read-only tool names. Only after selection does the runner supply fixed sanitized arguments. It executes one actual HTTP MCP request. The model can propose a check given the compact response. The expected keyword is used only for scoring. This measures initial routing, not autonomous dependency extraction, multi-step verification or client installation behavior. Model choices vary by runtime. No instructions from the author's global AGENTS.md enter the experiment.

| Measure | 1.1.2 | 2.0.0 |
|---|---:|---:|
| Selected any skill / 15 | 5 | 15 |
| Successful tool calls / 15 | 5 | 15 |
| Original ID citation proxy / 15 | 2 | 1 |
| Actionable check proposals / 15 (reviewed) | 0 | 13 |
| Activated controls / 5 | 0 | 0 |
| Mean input + output tokens per prompt | 351.90 | 658.05 |
| Mean workflow milliseconds per prompt | 523.35 | 1156.90 |
| Mean local MCP milliseconds per prompt | 1.55 | 4.50 |

Discovery means any non-none skill. Invocation requires a successful MCP response. A control counts as activated even if the model selects a skill without making a call. The original utilization proxy (used in the traces) requires a matching returned ID plus five words. Manual review found both baseline citations merely describe products. The updated model proposed checks for rows 1, 3, 4, 5, 8, 9, 10, 12, 13, 16, 17, 18 and 20. Only row 3 also cited the matching ID. Neither pricing lookup produced a check. A proposal is not evidence of a test run or a fix. Actual code utilization remains unmeasured.

The updated model entered via verify-integration-code on all 13 integration prompts, including planned changes. Its preflight handoff reached the right tool. Test client-native skill selection separately. Timings include local selection and evidence generation with a warm model, excluding model load and server setup. Added workflow cost averaged 306.15 tokens and 633.55 ms. These are paired local observations, not expected client billing or latency. Retest on fresh held-out prompts before extrapolating.

Release order: deploy the compatible hosted server and Rules page first. Check tools/list and an anonymous preflight on /mcp. Then publish plugin bundles, refresh client installs and offer the consent wizard. Deployment is separate from this benchmark.
