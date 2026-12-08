import { callUpstreamTool } from "./client.js";

/**
 * Live integration test for the ChatGPT Apps SDK client against
 * https://capsules.nolandsoftwarellc.com/mcp.
 *
 * Reads NOLAND_CAPSULES_OWNER_KEY from the environment without ever
 * printing, logging, or writing the key.
 */
async function main(): Promise<void> {
  const ownerKey = process.env.NOLAND_CAPSULES_OWNER_KEY;
  if (!ownerKey) {
    console.error("FAIL: NOLAND_CAPSULES_OWNER_KEY environment variable is required for live test.");
    process.exit(1);
  }

  // 1. Search for the free LLM and cloud GPU pricing pack
  const search = await callUpstreamTool(
    "search_capsules",
    { query: "LLM cloud GPU pricing" },
    { apiKey: ownerKey }
  );
  if (search.isError || !search.text.includes("live-llm-cloud-gpu-pricing-matrix")) {
    console.error("FAIL: search_capsules did not return live-llm-cloud-gpu-pricing-matrix");
    process.exit(1);
  }
  console.log("PASS: search_capsules found live-llm-cloud-gpu-pricing-matrix");

  // 2. Preview the pack
  const preview = await callUpstreamTool(
    "preview_capsule",
    { id: "live-llm-cloud-gpu-pricing-matrix" },
    { apiKey: ownerKey }
  );
  if (preview.isError || !preview.text.includes("Noland-Commercial-Use-1.0")) {
    console.error("FAIL: preview_capsule did not return expected manifest/license");
    process.exit(1);
  }
  console.log("PASS: preview_capsule returned manifest and Noland-Commercial-Use-1.0 license");

  // 3. Download (list files)
  const listFiles = await callUpstreamTool(
    "download_capsule",
    { id: "live-llm-cloud-gpu-pricing-matrix" },
    { apiKey: ownerKey }
  );
  const listParsed = listFiles.parsed as { files?: Array<{ path: string }>; version?: string } | undefined;
  const gpuCsv = listParsed?.files?.find((f) => f.path.endsWith("data/gpu_prices.csv"));
  if (listFiles.isError || !gpuCsv) {
    console.error("FAIL: download_capsule did not list data/gpu_prices.csv");
    process.exit(1);
  }
  console.log(`PASS: download_capsule listed ${listParsed?.files?.length ?? 0} files (version ${listParsed?.version ?? "unknown"})`);

  // 4. Download (read CSV content)
  const readCsv = await callUpstreamTool(
    "download_capsule",
    {
      id: "live-llm-cloud-gpu-pricing-matrix",
      path: gpuCsv.path,
      max_chars: 500,
    },
    { apiKey: ownerKey }
  );
  if (readCsv.isError || !readCsv.text.includes("price_usd_per_hour")) {
    console.error("FAIL: download_capsule did not return expected CSV headers from gpu_prices.csv");
    process.exit(1);
  }
  console.log("PASS: download_capsule read data/gpu_prices.csv successfully");
}

main().catch((err) => {
  console.error("FAIL:", err instanceof Error ? err.message : String(err));
  process.exit(1);
});
