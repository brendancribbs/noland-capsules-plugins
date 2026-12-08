import readline from "node:readline";

const UPSTREAM_URL = process.env.NOLAND_CAPSULES_URL || "https://capsules.nolandsoftwarellc.com/mcp";

function getConfiguredApiKey(): string | undefined {
  const raw = process.env.NOLAND_CAPSULES_API_KEY;
  if (!raw) return undefined;
  const trimmed = raw.trim();
  // Guard against unresolved template placeholders when user leaves optional field blank
  if (!trimmed || trimmed.startsWith("${user_config.")) return undefined;
  return trimmed;
}

interface JsonRpcRequest {
  jsonrpc?: string;
  id?: string | number | null;
  method?: string;
  params?: unknown;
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

  // JSON-RPC notifications (no id) such as notifications/initialized do not expect a response
  const isNotification = msg.id === undefined;

  const headers: Record<string, string> = {
    "Content-Type": "application/json",
    "Accept": "application/json, text/event-stream",
    "User-Agent": "noland-context-capsules-mcpb/1.0.0",
  };

  const apiKey = getConfiguredApiKey();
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

// Serialize requests in order to keep stdio framing clean
let chain: Promise<void> = Promise.resolve();
rl.on("line", (line) => {
  chain = chain.then(() => forwardMessage(line));
});
