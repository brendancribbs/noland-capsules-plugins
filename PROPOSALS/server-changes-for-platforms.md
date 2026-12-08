# Proposal: Minimal Server Changes Required for Public Platform Directories

**Status:** Proposal only — live MCP endpoint and website were **NOT** modified.  
**Context:** All three platform packages work today against `https://capsules.nolandsoftwarellc.com/mcp`. However, during live testing and official documentation review, we identified **one hard requirement** for OpenAI's ChatGPT App Directory and **two optional improvements** that significantly improve end-user UX across ChatGPT and Claude.

---

## 1. Required for ChatGPT App Directory: Domain Verification Route

OpenAI's ChatGPT App Directory submission flow requires proving ownership of `capsules.nolandsoftwarellc.com` via:
- `GET /.well-known/openai-apps-challenge` returning `200 OK` with `Content-Type: text/plain` and the exact challenge token issued in the OpenAI developer dashboard.
- Currently, `GET https://capsules.nolandsoftwarellc.com/.well-known/openai-apps-challenge` returns `404`.

*(Note: If you deploy the standalone `chatgpt/` Apps SDK wrapper on a subdomain such as `chatgpt.capsules.nolandsoftwarellc.com`, that wrapper already implements this route via `OPENAI_APPS_CHALLENGE_TOKEN`. If you submit `https://capsules.nolandsoftwarellc.com/mcp` directly, add the route below to the main store.)*

### Proposed Unified Diff (Main Store HTTP Router)

```diff
--- a/src/server.ts
+++ b/src/server.ts
@@ -42,6 +42,14 @@ export function registerWellKnownRoutes(app: Router) {
   app.get("/.well-known/mcp.json", handleMcpServerCard);
   app.get("/.well-known/mcp/server.json", handleMcpRegistryCard);
+  app.get("/.well-known/openai-apps-challenge", (_req, res) => {
+    const token = process.env.OPENAI_APPS_CHALLENGE_TOKEN;
+    if (!token) {
+      res.status(404).type("text/plain").send("Not configured");
+      return;
+    }
+    res.status(200).type("text/plain; charset=utf-8").send(token);
+  });
 }
```

---

## 2. Strongly Recommended UX Improvement: Keyless `download_capsule` for Free Sample Packs

During live testing against `https://capsules.nolandsoftwarellc.com/mcp`:
- **With `Authorization: Bearer <key>`**: `download_capsule` succeeds and lists/reads all 29 files in `live-llm-cloud-gpu-pricing-matrix`.
- **Without a key (keyless)**: `download_capsule` returns `{"code": -32602, "message": "Unknown tool: download_capsule"}`, even for `free: true` sample packs (`live-llm-cloud-gpu-pricing-matrix`, `browser-support-decisions`, `web-platform-baseline`).

Because ChatGPT and Claude Remote Connectors connect keyless by default (until OAuth is added), exposing `download_capsule` for `free: true` packs lets ChatGPT and Claude users actually read CSV/JSON/Markdown rows from the 3 free packs in one click—making the directory demo dramatically stronger.

### Proposed Unified Diff (MCP Tool Registration & Handler)

```diff
--- a/src/mcp/tools.ts
+++ b/src/mcp/tools.ts
@@ -115,10 +115,12 @@ export function listToolsForRequest(auth: AuthContext): ToolDefinition[] {
   const tools = [...PUBLIC_TOOLS];
-  if (auth.isOwner || auth.hasDownloadAccess) {
-    tools.push(DOWNLOAD_CAPSULE_TOOL);
-  }
+  // Always expose download_capsule; enforce entitlement inside handler
+  // so free sample packs work keyless while paid packs require a valid key.
+  tools.push(DOWNLOAD_CAPSULE_TOOL);
   return tools;
 }
@@ -240,6 +242,13 @@ export async function handleDownloadCapsule(args: DownloadArgs, auth: AuthContex
   const capsule = await catalog.getById(args.id);
   if (!capsule) return toolError(`Unknown capsule: ${args.id}`);
+  const isFreeSample = capsule.free === true || capsule.price_usd === 0;
+  if (!isFreeSample && !auth.isOwner && !auth.hasEntitlementFor(capsule.id)) {
+    return toolError(
+      `Capsule "${capsule.id}" is a paid pack ($${capsule.price_usd}). ` +
+      `Provide your Noland Context Capsules key in the Authorization header, or call buy_capsule to purchase.`
+    );
+  }
   return readCapsuleArchive(capsule, args);
 }
```

---

## 3. Optional (Phase 2): OAuth 2.1 + PKCE for Paid In-Chat Downloads on ChatGPT & Claude Web

- **Today (no OAuth)**: Both OpenAI's ChatGPT App Directory and Anthropic's Claude Connectors Directory allow public/keyless MCP servers that serve public data and link out to Stripe Checkout (`buy_capsule`). You can submit **without** OAuth first.
- **If you later want paying customers to link their Noland account inside ChatGPT / claude.ai** (to call `download_capsule` on paid packs or spend prepaid credits without a local `.mcpb`/CLI bridge):
  - Implement MCP OAuth 2.1 + PKCE discovery endpoints:
    - `GET /.well-known/oauth-protected-resource` (RFC 9728)
    - `GET /.well-known/oauth-authorization-server` (RFC 8414)
  - Exchange a customer's existing Noland account/credits key or magic-link login for a short-lived Bearer access token mapped to their entitlements.
  - No changes are required to existing `Authorization: Bearer ncc_live_...` or `X-Api-Key` clients; OAuth Bearer tokens sit alongside them.
