import { spawn } from "node:child_process";
import path from "node:path";
import readline from "node:readline";
import { fileURLToPath } from "node:url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const entryPoint = path.join(__dirname, "index.js");

async function main(): Promise<void> {
  const ownerKey = process.env.NOLAND_CAPSULES_OWNER_KEY;
  if (!ownerKey) {
    console.error("FAIL: NOLAND_CAPSULES_OWNER_KEY environment variable is required.");
    process.exit(1);
  }

  const child = spawn(process.execPath, [entryPoint], {
    env: {
      ...process.env,
      NOLAND_CAPSULES_API_KEY: ownerKey,
      NOLAND_CAPSULES_URL: "https://capsules.nolandsoftwarellc.com/mcp",
    },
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
    console.log("PASS: stdio bridge initialize");

    const search = await rpc("tools/call", {
      name: "search_capsules",
      arguments: { query: "LLM cloud GPU pricing" },
    });
    const searchText = search.result?.content?.[0]?.text ?? "";
    if (!searchText.includes("live-llm-cloud-gpu-pricing-matrix")) {
      throw new Error("search_capsules missing expected pack");
    }
    console.log("PASS: stdio bridge search_capsules");

    const preview = await rpc("tools/call", {
      name: "preview_capsule",
      arguments: { id: "live-llm-cloud-gpu-pricing-matrix" },
    });
    const previewText = preview.result?.content?.[0]?.text ?? "";
    if (!previewText.includes("Noland-Commercial-Use-1.0")) {
      throw new Error("preview_capsule missing license");
    }
    console.log("PASS: stdio bridge preview_capsule");

    const dlList = await rpc("tools/call", {
      name: "download_capsule",
      arguments: { id: "live-llm-cloud-gpu-pricing-matrix" },
    });
    const dlListData = JSON.parse(dlList.result?.content?.[0]?.text ?? "{}") as {
      files?: Array<{ path: string }>;
    };
    const gpuCsv = dlListData.files?.find((f) => f.path.endsWith("data/gpu_prices.csv"));
    if (!gpuCsv) throw new Error("download_capsule missing gpu_prices.csv");
    console.log(`PASS: stdio bridge download_capsule (listed ${dlListData.files?.length ?? 0} files)`);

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
    console.log("PASS: stdio bridge download_capsule (read data/gpu_prices.csv)");
  } finally {
    child.stdin.end();
    child.kill();
  }
}

main().catch((err) => {
  console.error("FAIL:", err instanceof Error ? err.message : String(err));
  process.exit(1);
});
