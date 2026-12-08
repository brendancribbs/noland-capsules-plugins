import { callUpstreamTool } from "./client.js";
import { readFreeSampleCapsule } from "./free-sample.js";

/**
 * Live integration test for the ChatGPT Apps SDK package against
 * https://capsules.nolandsoftwarellc.com.
 *
 * Tests BOTH:
 * 1. Keyless mode (no account, no key, no subscription) for free sample packs
 * 2. Authenticated mode using NOLAND_CAPSULES_OWNER_KEY (never logged or printed)
 */
async function main(): Promise<void> {
  // --- PART 1: Keyless free-sample mode (no key, no purchase, no subscription) ---
  const keylessSearch = await callUpstreamTool("search_capsules", { free_only: true });
  if (keylessSearch.isError || !keylessSearch.text.includes("live-llm-cloud-gpu-pricing-matrix")) {
    console.error("FAIL: keyless search_capsules did not return free sample packs");
    process.exit(1);
  }
  console.log("PASS [keyless]: search_capsules(free_only: true) found free sample packs");

  const keylessPreview = await callUpstreamTool("preview_capsule", {
    id: "live-llm-cloud-gpu-pricing-matrix",
  });
  if (keylessPreview.isError || !keylessPreview.text.includes("Noland-Commercial-Use-1.0")) {
    console.error("FAIL: keyless preview_capsule failed");
    process.exit(1);
  }
  console.log("PASS [keyless]: preview_capsule returned manifest and license");

  const keylessList = await readFreeSampleCapsule({ id: "live-llm-cloud-gpu-pricing-matrix" });
  const keylessParsed = keylessList.parsed as { files?: Array<{ path: string }>; checksum_verified?: boolean } | undefined;
  const freeGpuCsv = keylessParsed?.files?.find((f) => f.path.endsWith("data/gpu_prices.csv"));
  if (keylessList.isError || !freeGpuCsv || !keylessParsed?.checksum_verified) {
    console.error("FAIL: keyless free-sample download_capsule failed");
    process.exit(1);
  }
  console.log(`PASS [keyless]: free-sample download listed ${keylessParsed?.files?.length ?? 0} files (SHA-256 verified)`);

  const keylessCsv = await readFreeSampleCapsule({
    id: "live-llm-cloud-gpu-pricing-matrix",
    path: freeGpuCsv.path,
    max_chars: 500,
  });
  if (keylessCsv.isError || !keylessCsv.text.includes("price_usd_per_hour")) {
    console.error("FAIL: keyless free-sample file read missing CSV columns");
    process.exit(1);
  }
  console.log("PASS [keyless]: free-sample read data/gpu_prices.csv with zero key/subscription");

  // --- PART 2: Authenticated mode (with owner key from env) ---
  const ownerKey = process.env.NOLAND_CAPSULES_OWNER_KEY;
  if (!ownerKey) {
    console.log("SKIP [auth]: NOLAND_CAPSULES_OWNER_KEY not set");
    return;
  }

  const authList = await callUpstreamTool(
    "download_capsule",
    { id: "live-llm-cloud-gpu-pricing-matrix" },
    { apiKey: ownerKey }
  );
  if (authList.isError || !authList.text.includes("gpu_prices.csv")) {
    console.error("FAIL [auth]: download_capsule failed");
    process.exit(1);
  }
  console.log("PASS [auth]: authenticated download_capsule verified");
}

main().catch((err) => {
  console.error("FAIL:", err instanceof Error ? err.message : String(err));
  process.exit(1);
});
