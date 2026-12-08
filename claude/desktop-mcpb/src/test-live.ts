import { spawn } from "node:child_process";
import path from "node:path";
import readline from "node:readline";
import { fileURLToPath } from "node:url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const entryPoint = path.join(__dirname, "index.js");

async function runBridgeSession(label: string, apiKey?: string): Promise<void> {
  const env: NodeJS.ProcessEnv = {
    ...process.env,
    NOLAND_CAPSULES_URL: "https://capsules.nolandsoftwarellc.com/mcp",
  };
  if (apiKey) {
    env.NOLAND_CAPSULES_API_KEY = apiKey;
  } else {
    delete env.NOLAND_CAPSULES_API_KEY;
  }

  const child = spawn(process.execPath, [entryPoint], {
    env,
    stdio: ["pipe", "pipe", "inherit"],
  });

  const rl = readline.createInterface({ input: child.stdout });
  const pending = new Map<number, (val: unknown) => void>();

  rl.on("line", (line) => {
    const parsed = JSON.parse(line) as { id?: number };
    if (typeof parsed.id === "number" && pending.has(parsed.id)) {
      const resolve = pending.get(parsed.id)!;
      pending.delete(parsed.id);
      resolve(parsed);
    }
  });

  let nextId = 1;
  function rpc(method: string, params: Record<string, unknown>): Promise<any> {
    const id = nextId++;
    return new Promise((resolve, reject) => {
      const timer = setTimeout(() => reject(new Error(`Timeout waiting for ${method}`)), 15000);
      pending.set(id, (val) => {
        clearTimeout(timer);
        resolve(val);
      });
      child.stdin.write(JSON.stringify({ jsonrpc: "2.0", id, method, params }) + "\n");
    });
  }

  try {
    const init = await rpc("initialize", {
      protocolVersion: "2025-03-26",
      capabilities: {},
      clientInfo: { name: "mcpb-live-test", version: "1.0.0" },
    });
    if (!init.result?.serverInfo) throw new Error("initialize failed");

    const toolsList = await rpc("tools/list", {});
    const toolNames = (toolsList.result?.tools ?? []).map((t: { name: string }) => t.name);
    if (!toolNames.includes("download_capsule")) {
      throw new Error(`download_capsule missing from tools/list in ${label} mode`);
    }
    console.log(`PASS [${label}]: initialize + tools/list (${toolNames.length} tools including download_capsule)`);

    const search = await rpc("tools/call", {
      name: "search_capsules",
      arguments: { query: "LLM cloud GPU pricing" },
    });
    const searchText = search.result?.content?.[0]?.text ?? "";
    if (!searchText.includes("live-llm-cloud-gpu-pricing-matrix")) {
      throw new Error("search_capsules missing expected pack");
    }
    console.log(`PASS [${label}]: search_capsules`);

    const preview = await rpc("tools/call", {
      name: "preview_capsule",
      arguments: { id: "live-llm-cloud-gpu-pricing-matrix" },
    });
    const previewText = preview.result?.content?.[0]?.text ?? "";
    if (!previewText.includes("Noland-Commercial-Use-1.0")) {
      throw new Error("preview_capsule missing license");
    }
    console.log(`PASS [${label}]: preview_capsule`);

    const dlList = await rpc("tools/call", {
      name: "download_capsule",
      arguments: { id: "live-llm-cloud-gpu-pricing-matrix" },
    });
    const dlListData = JSON.parse(dlList.result?.content?.[0]?.text ?? "{}") as {
      files?: Array<{ path: string }>;
    };
    const gpuCsv = dlListData.files?.find((f) => f.path.endsWith("data/gpu_prices.csv"));
    if (!gpuCsv) throw new Error("download_capsule missing gpu_prices.csv");
    console.log(`PASS [${label}]: download_capsule listed ${dlListData.files?.length ?? 0} files`);

    const dlFile = await rpc("tools/call", {
      name: "download_capsule",
      arguments: {
        id: "live-llm-cloud-gpu-pricing-matrix",
        path: gpuCsv.path,
        max_chars: 400,
      },
    });
    const dlFileText = dlFile.result?.content?.[0]?.text ?? "";
    if (!dlFileText.includes("price_usd_per_hour")) {
      throw new Error("download_capsule file read missing CSV columns");
    }
    console.log(`PASS [${label}]: download_capsule read data/gpu_prices.csv`);
  } finally {
    child.stdin.end();
    child.kill();
  }
}

async function main(): Promise<void> {
  // 1. Keyless mode: zero API key, zero purchase, zero subscription
  await runBridgeSession("keyless-free-sample");

  // 2. Authenticated mode (owner key from env, never logged)
  const ownerKey = process.env.NOLAND_CAPSULES_OWNER_KEY;
  if (ownerKey) {
    await runBridgeSession("authenticated", ownerKey);
  }
}

main().catch((err) => {
  console.error("FAIL:", err instanceof Error ? err.message : String(err));
  process.exit(1);
});
