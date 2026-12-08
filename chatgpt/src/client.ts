export const DEFAULT_UPSTREAM_URL = "https://capsules.nolandsoftwarellc.com/mcp";

export interface JsonRpcResponse {
  jsonrpc: "2.0";
  id: number | string | null;
  result?: {
    content?: Array<{ type: string; text?: string }>;
    isError?: boolean;
    [key: string]: unknown;
  };
  error?: {
    code: number;
    message: string;
    data?: unknown;
  };
}

export interface UpstreamCallOptions {
  upstreamUrl?: string;
  apiKey?: string;
}

/**
 * Stateless JSON-RPC 2.0 client for the shared Noland Context Capsules endpoint.
 * Auth keys are passed exclusively in the Authorization header — never in URLs,
 * logs, or error messages.
 */
export async function callUpstreamTool(
  toolName: string,
  args: Record<string, unknown>,
  options: UpstreamCallOptions = {}
): Promise<{ text: string; parsed?: unknown; isError: boolean }> {
  const url = options.upstreamUrl ?? process.env.NOLAND_CAPSULES_URL ?? DEFAULT_UPSTREAM_URL;
  const headers: Record<string, string> = {
    "Content-Type": "application/json",
    "Accept": "application/json, text/event-stream",
    "User-Agent": "noland-context-capsules-chatgpt-app/1.0.0",
  };

  if (options.apiKey && options.apiKey.trim().length > 0) {
    headers["Authorization"] = `Bearer ${options.apiKey.trim()}`;
  }

  const response = await fetch(url, {
    method: "POST",
    headers,
    body: JSON.stringify({
      jsonrpc: "2.0",
      id: Date.now(),
      method: "tools/call",
      params: {
        name: toolName,
        arguments: args,
      },
    }),
  });

  const rawBody = await response.text();
  if (!response.ok) {
    return {
      text: `Upstream error (HTTP ${response.status}) while calling ${toolName}.`,
      isError: true,
    };
  }

  let payload: JsonRpcResponse;
  try {
    payload = JSON.parse(rawBody) as JsonRpcResponse;
  } catch {
    return {
      text: `Unexpected non-JSON response from upstream while calling ${toolName}.`,
      isError: true,
    };
  }

  if (payload.error) {
    return {
      text: `Upstream tool error (${payload.error.code}): ${payload.error.message}`,
      isError: true,
    };
  }

  const text =
    payload.result?.content
      ?.filter((c) => c.type === "text" && typeof c.text === "string")
      .map((c) => c.text as string)
      .join("\n") ?? "";

  let parsed: unknown;
  try {
    parsed = JSON.parse(text);
  } catch {
    parsed = undefined;
  }

  return {
    text,
    parsed,
    isError: Boolean(payload.result?.isError),
  };
}
