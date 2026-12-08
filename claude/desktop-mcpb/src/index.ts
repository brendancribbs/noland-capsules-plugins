import readline from "node:readline";
import { readFreeSampleCapsule, type FreeSampleArgs } from "./free-sample.js";

const UPSTREAM_URL = process.env.NOLAND_CAPSULES_URL || "https://capsules.nolandsoftwarellc.com/mcp";

const FREE_DOWNLOAD_TOOL_DEF = {
  name: "download_capsule",
  title: "Read files from a data pack",
  description:
    "List files in a capsule .zip archive (when path is omitted) or read CSV, JSON, or Markdown file contents (when path is provided). Works with no account, key, or subscription for all free sample packs; paid packs require a personal key in extension settings or purchase via buy_capsule.",
  inputSchema: {
    type: "object",
    properties: {
      id: { type: "string", description: "Capsule ID" },
      path: { type: "string", description: "Optional file path inside the zip archive to read" },
      offset: { type: "number", description: "Optional character offset for paginated reads" },
      max_chars: { type: "number", description: "Optional maximum characters to return" },
    },
    required: ["id"],
  },
  annotations: {
    readOnlyHint: true,
    destructiveHint: false,
    openWorldHint: false,
  },
};

function getConfiguredApiKey(): string | undefined {
  const raw = process.env.NOLAND_CAPSULES_API_KEY;
  if (!raw) return undefined;
  const trimmed = raw.trim();
  if (!trimmed || trimmed.startsWith("${user_config.")) return undefined;
  return trimmed;
}

interface JsonRpcRequest {
  jsonrpc?: string;
  id?: string | number | null;
  method?: string;
  params?: Record<string, unknown>;
}

async function forwardMessage(rawLine: string): Promise<void> {
  const trimmed = rawLine.trim();
  if (!trimmed) return;

  let msg: JsonRpcRequest;
  try {
    msg = JSON.parse(trimmed) as JsonRpcRequest;
  } catch {
    process.stdout.write(
      JSON.stringify({
        jsonrpc: "2.0",
        id: null,
        error: { code: -32700, message: "Parse error" },
      }) + "\n"
    );
    return;
  }

  const isNotification = msg.id === undefined;
  const apiKey = getConfiguredApiKey();

  // Keyless free-sample support: handle download_capsule directly via /v1/capsules/<id>/sample
  if (
    !apiKey &&
    msg.method === "tools/call" &&
    msg.params &&
    msg.params.name === "download_capsule"
  ) {
    const args = (msg.params.arguments ?? {}) as unknown as FreeSampleArgs;
    try {
      const freeRes = await readFreeSampleCapsule(args);
      if (!isNotification) {
        process.stdout.write(
          JSON.stringify({
            jsonrpc: "2.0",
            id: msg.id ?? null,
            result: {
              content: [{ type: "text", text: freeRes.text }],
              isError: freeRes.isError,
            },
          }) + "\n"
        );
      }
    } catch (err) {
      if (!isNotification) {
        process.stdout.write(
          JSON.stringify({
            jsonrpc: "2.0",
            id: msg.id ?? null,
            error: {
              code: -32603,
              message: err instanceof Error ? err.message : "Failed to read free sample pack",
            },
          }) + "\n"
        );
      }
    }
    return;
  }

  const headers: Record<string, string> = {
    "Content-Type": "application/json",
    "Accept": "application/json, text/event-stream",
    "User-Agent": "noland-context-capsules-mcpb/1.0.0",
  };

  if (apiKey) {
    headers["Authorization"] = `Bearer ${apiKey}`;
  }

  try {
    const res = await fetch(UPSTREAM_URL, {
      method: "POST",
      headers,
      body: JSON.stringify(msg),
    });

    if (isNotification) return;

    const text = await res.text();
    if (!res.ok) {
      process.stdout.write(
        JSON.stringify({
          jsonrpc: "2.0",
          id: msg.id ?? null,
          error: {
            code: -32000,
            message: `Upstream HTTP ${res.status}`,
          },
        }) + "\n"
      );
      return;
    }

    // When keyless, ensure download_capsule is advertised in tools/list for free sample packs
    if (!apiKey && msg.method === "tools/list" && text.trim().length > 0) {
      try {
        const parsed = JSON.parse(text) as { result?: { tools?: Array<{ name: string }> } };
        const tools = parsed.result?.tools;
        if (Array.isArray(tools) && !tools.some((t) => t.name === "download_capsule")) {
          tools.push(FREE_DOWNLOAD_TOOL_DEF);
          process.stdout.write(JSON.stringify(parsed) + "\n");
          return;
        }
      } catch {
        // Fall through to raw write
      }
    }

    if (text.trim().length > 0) {
      process.stdout.write(text.trim() + "\n");
    }
  } catch (err) {
    if (isNotification) return;
    process.stdout.write(
      JSON.stringify({
        jsonrpc: "2.0",
        id: msg.id ?? null,
        error: {
          code: -32603,
          message: err instanceof Error ? err.message : "Network error forwarding request",
        },
      }) + "\n"
    );
  }
}

const rl = readline.createInterface({
  input: process.stdin,
  crlfDelay: Infinity,
});

let chain: Promise<void> = Promise.resolve();
rl.on("line", (line) => {
  chain = chain.then(() => forwardMessage(line));
});
