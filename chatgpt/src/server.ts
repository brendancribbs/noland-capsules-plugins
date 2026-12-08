import http from "node:http";
import { McpServer } from "@modelcontextprotocol/sdk/server/mcp.js";
import { StreamableHTTPServerTransport } from "@modelcontextprotocol/sdk/server/streamableHttp.js";
import { z } from "zod";
import { callUpstreamTool, DEFAULT_UPSTREAM_URL } from "./client.js";
import { readFreeSampleCapsule } from "./free-sample.js";
import { CAPSULE_WIDGET_URI, renderCapsuleWidgetHtml } from "./widget.js";

function extractUserApiKey(req: http.IncomingMessage): string | undefined {
  const auth = req.headers["authorization"];
  if (typeof auth === "string" && auth.toLowerCase().startsWith("bearer ")) {
    const token = auth.slice(7).trim();
    if (token) return token;
  }
  const xKey = req.headers["x-api-key"];
  if (typeof xKey === "string" && xKey.trim()) {
    return xKey.trim();
  }
  return undefined;
}

export function createAppsSdkServer(apiKey?: string): McpServer {
  const server = new McpServer({
    name: "noland-context-capsules",
    version: "1.0.0",
  });

  // Register interactive ChatGPT Apps SDK widget resource
  server.resource(
    "capsule-catalog-widget",
    CAPSULE_WIDGET_URI,
    {
      description: "Interactive card view for Noland Context Capsules search and preview results.",
      mimeType: "text/html+skybridge",
    },
    async () => ({
      contents: [
        {
          uri: CAPSULE_WIDGET_URI,
          mimeType: "text/html+skybridge",
          text: renderCapsuleWidgetHtml(),
          _meta: {
            "openai/widgetPrefersBorder": true,
            "openai/widgetCSP": {
              connect_domains: ["https://capsules.nolandsoftwarellc.com"],
              resource_domains: ["https://capsules.nolandsoftwarellc.com"],
            },
          },
        },
      ],
    })
  );

  server.registerTool(
    "search_capsules",
    {
      title: "Search reference data packs",
      description:
        "Search the Noland Context Capsules catalog of verified reference data packs (pricing tables, specs, lists, regulations, benchmarks). Returns pack id, title, price, verification date, valid_until date, and sample/manifest links.",
      inputSchema: {
        query: z.string().optional().describe("Search keywords, e.g. 'LLM GPU pricing' or 'EU AI Act'"),
        tag: z.string().optional().describe("Optional category or topic tag"),
        free_only: z.boolean().optional().describe("Only return free sample packs"),
        max_price_usd: z.number().optional().describe("Maximum one-time price in USD"),
        limit: z.number().int().min(1).max(50).optional().describe("Maximum number of results"),
      },
      annotations: {
        readOnlyHint: true,
        destructiveHint: false,
        openWorldHint: true,
      },
      _meta: {
        "openai/outputTemplate": CAPSULE_WIDGET_URI,
        "openai/toolInvocation/invoking": "Searching Noland Context Capsules...",
        "openai/toolInvocation/invoked": "Found reference data packs.",
      },
    },
    async (args) => {
      const res = await callUpstreamTool("search_capsules", args, { apiKey });
      return {
        content: [{ type: "text", text: res.text }],
        structuredContent:
          res.parsed && typeof res.parsed === "object"
            ? (res.parsed as Record<string, unknown>)
            : undefined,
        isError: res.isError,
      };
    }
  );

  server.registerTool(
    "preview_capsule",
    {
      title: "Preview a reference data pack",
      description:
        "Inspect a capsule's manifest, license (Noland-Commercial-Use-1.0), provenance, verification counts, validity window, file schemas, and sample rows before downloading or purchasing.",
      inputSchema: {
        id: z.string().describe("Capsule ID, e.g. 'live-llm-cloud-gpu-pricing-matrix'"),
      },
      annotations: {
        readOnlyHint: true,
        destructiveHint: false,
        openWorldHint: true,
      },
      _meta: {
        "openai/outputTemplate": CAPSULE_WIDGET_URI,
        "openai/toolInvocation/invoking": "Loading pack manifest and sample rows...",
        "openai/toolInvocation/invoked": "Loaded pack preview.",
      },
    },
    async (args) => {
      const res = await callUpstreamTool("preview_capsule", args, { apiKey });
      return {
        content: [{ type: "text", text: res.text }],
        structuredContent:
          res.parsed && typeof res.parsed === "object"
            ? (res.parsed as Record<string, unknown>)
            : undefined,
        isError: res.isError,
      };
    }
  );

  server.registerTool(
    "download_capsule",
    {
      title: "Read files from a data pack",
      description:
        "List files in a capsule .zip archive (when path is omitted) or read CSV, JSON, or Markdown file contents (when path is provided). Works with no account, key, or subscription for all free sample packs; paid packs require a user key in the Authorization header or purchase via buy_capsule.",
      inputSchema: {
        id: z.string().describe("Capsule ID"),
        path: z.string().optional().describe("File path inside the zip archive to read"),
        offset: z.number().int().min(0).optional().describe("Character offset for paginated reads"),
        max_chars: z.number().int().min(100).max(50000).optional().describe("Maximum characters to return"),
      },
      annotations: {
        readOnlyHint: true,
        destructiveHint: false,
        openWorldHint: false,
      },
    },
    async (args) => {
      if (apiKey) {
        const res = await callUpstreamTool("download_capsule", args, { apiKey });
        if (!res.isError) {
          return {
            content: [{ type: "text", text: res.text }],
            isError: false,
          };
        }
      }
      // Keyless fallback: serve free sample packs directly from /v1/capsules/<id>/sample
      const freeRes = await readFreeSampleCapsule(args);
      return {
        content: [{ type: "text", text: freeRes.text }],
        isError: freeRes.isError,
      };
    }
  );

  server.registerTool(
    "buy_capsule",
    {
      title: "Start a Stripe checkout order",
      description:
        "Create an order for a paid reference data pack and return the Stripe Checkout URL and download instructions. A human always completes payment on Stripe Checkout unless paying with a prepaid credits key.",
      inputSchema: {
        id: z.string().describe("Capsule ID to purchase"),
      },
      annotations: {
        readOnlyHint: false,
        destructiveHint: false,
        idempotentHint: false,
        openWorldHint: true,
      },
    },
    async (args) => {
      const res = await callUpstreamTool("buy_capsule", args, { apiKey });
      return {
        content: [{ type: "text", text: res.text }],
        isError: res.isError,
      };
    }
  );

  server.registerTool(
    "check_capsule_rows",
    {
      title: "Check rows against evidence rules",
      description:
        "Read-only check for capsule-standard-1.1 packs: verify row freshness, required fields, and check_method evidence status.",
      inputSchema: {
        id: z.string().describe("Capsule ID"),
        row_ids: z.array(z.string()).optional().describe("Specific row IDs to check"),
        max_age_days: z.number().optional().describe("Maximum allowed age in days"),
        required_fields: z.array(z.string()).optional().describe("Required non-empty fields"),
        require_value_compared: z.boolean().optional().describe("Require value_compared_to_source check method"),
      },
      annotations: {
        readOnlyHint: true,
        destructiveHint: false,
        openWorldHint: false,
      },
    },
    async (args) => {
      const res = await callUpstreamTool("check_capsule_rows", args, { apiKey });
      return {
        content: [{ type: "text", text: res.text }],
        isError: res.isError,
      };
    }
  );

  server.registerTool(
    "request_capsule",
    {
      title: "Request a new reference data pack",
      description:
        "Submit a request for a verified reference data pack that is not yet in the Noland Context Capsules catalog.",
      inputSchema: {
        topic: z.string().describe("Short topic name for the requested dataset"),
        description: z.string().describe("What data, tables, or rules you need"),
        fields: z.string().optional().describe("Desired columns or fields"),
        coverage: z.string().optional().describe("Regions, vendors, or scope to cover"),
        freshness: z.string().optional().describe("Desired refresh cadence"),
        intended_use: z.string().optional().describe("How your agent or workflow will use it"),
        max_price: z.number().optional().describe("Target one-time price in USD"),
        contact: z.string().optional().describe("Optional email to be notified if published"),
      },
      annotations: {
        readOnlyHint: false,
        destructiveHint: false,
        idempotentHint: false,
        openWorldHint: false,
      },
    },
    async (args) => {
      const res = await callUpstreamTool("request_capsule", args, { apiKey });
      return {
        content: [{ type: "text", text: res.text }],
        isError: res.isError,
      };
    }
  );

  server.registerTool(
    "report_capsule_outcome",
    {
      title: "Report download quality outcome",
      description:
        "Report checksum verification, schema validity, and usefulness after downloading a paid pack.",
      inputSchema: {
        order_id: z.string().describe("Order ID from purchase"),
        download_token: z.string().describe("Download token from order"),
        checksum_matched: z.boolean().describe("Whether zip SHA-256 matched the manifest"),
        schema_valid: z.boolean().describe("Whether CSV/JSON files validated against schemas"),
        useful_for_task: z.boolean().describe("Whether the pack met the task need"),
        stale_or_error_note: z.string().optional().describe("Optional note on stale rows or errors"),
      },
      annotations: {
        readOnlyHint: false,
        destructiveHint: false,
        idempotentHint: false,
        openWorldHint: false,
      },
    },
    async (args) => {
      const res = await callUpstreamTool("report_capsule_outcome", args, { apiKey });
      return {
        content: [{ type: "text", text: res.text }],
        isError: res.isError,
      };
    }
  );

  return server;
}

export function startHttpServer(port = Number(process.env.PORT ?? 8787)): http.Server {
  const httpServer = http.createServer(async (req, res) => {
    const url = new URL(req.url ?? "/", `http://${req.headers.host ?? "localhost"}`);

    if (req.method === "GET" && url.pathname === "/health") {
      res.writeHead(200, { "Content-Type": "application/json" });
      res.end(JSON.stringify({ ok: true, upstream: process.env.NOLAND_CAPSULES_URL ?? DEFAULT_UPSTREAM_URL }));
      return;
    }

    // OpenAI ChatGPT App Directory domain verification endpoint
    if (req.method === "GET" && url.pathname === "/.well-known/openai-apps-challenge") {
      const token = process.env.OPENAI_APPS_CHALLENGE_TOKEN;
      if (!token) {
        res.writeHead(404, { "Content-Type": "text/plain" });
        res.end("OPENAI_APPS_CHALLENGE_TOKEN not configured");
        return;
      }
      res.writeHead(200, { "Content-Type": "text/plain; charset=utf-8" });
      res.end(token);
      return;
    }

    if (url.pathname === "/mcp") {
      if (req.method !== "POST") {
        res.writeHead(405, { "Content-Type": "application/json" });
        res.end(JSON.stringify({ error: "Method Not Allowed. Use POST for stateless Streamable HTTP." }));
        return;
      }

      const chunks: Buffer[] = [];
      for await (const chunk of req) {
        chunks.push(Buffer.isBuffer(chunk) ? chunk : Buffer.from(chunk));
      }
      let body: unknown;
      try {
        body = JSON.parse(Buffer.concat(chunks).toString("utf8"));
      } catch {
        res.writeHead(400, { "Content-Type": "application/json" });
        res.end(JSON.stringify({ error: "Invalid JSON body" }));
        return;
      }

      const userKey = extractUserApiKey(req);
      const mcpServer = createAppsSdkServer(userKey);
      const transport = new StreamableHTTPServerTransport({
        sessionIdGenerator: undefined,
        enableJsonResponse: true,
      });

      res.on("close", () => {
        void transport.close();
        void mcpServer.close();
      });

      await mcpServer.connect(transport);
      await transport.handleRequest(req, res, body);
      return;
    }

    res.writeHead(404, { "Content-Type": "application/json" });
    res.end(JSON.stringify({ error: "Not Found" }));
  });

  httpServer.listen(port, () => {
    console.log(`Noland Context Capsules ChatGPT Apps SDK server listening on http://localhost:${port}/mcp`);
  });

  return httpServer;
}

if (import.meta.url === `file://${process.argv[1]?.replace(/\\/g, "/")}` || process.argv[1]?.endsWith("server.js")) {
  startHttpServer();
}
