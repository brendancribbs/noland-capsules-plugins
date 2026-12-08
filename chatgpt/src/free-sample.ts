import crypto from "node:crypto";
import zlib from "node:zlib";

export const DEFAULT_STORE_BASE = "https://capsules.nolandsoftwarellc.com";

export interface ZipEntry {
  path: string;
  size: number;
  compressionMethod: number;
  compressedData: Buffer;
}

/**
 * Minimal zero-dependency ZIP parser supporting Stored (0) and Deflate (8)
 * entries via Central Directory records. Uses only Node built-in zlib/crypto.
 */
export function parseZipEntries(zipBuffer: Buffer): ZipEntry[] {
  // Locate End of Central Directory (EOCD) signature 0x06054b50
  let eocdOffset = -1;
  const minOffset = Math.max(0, zipBuffer.length - 65557);
  for (let i = zipBuffer.length - 22; i >= minOffset; i--) {
    if (zipBuffer.readUInt32LE(i) === 0x06054b50) {
      eocdOffset = i;
      break;
    }
  }
  if (eocdOffset === -1) {
    throw new Error("Invalid ZIP archive: EOCD signature not found");
  }

  const totalEntries = zipBuffer.readUInt16LE(eocdOffset + 10);
  const cdOffset = zipBuffer.readUInt32LE(eocdOffset + 16);

  const entries: ZipEntry[] = [];
  let cursor = cdOffset;

  for (let i = 0; i < totalEntries; i++) {
    if (zipBuffer.readUInt32LE(cursor) !== 0x02014b50) {
      throw new Error("Invalid ZIP archive: bad Central Directory header");
    }

    const compressionMethod = zipBuffer.readUInt16LE(cursor + 10);
    const compressedSize = zipBuffer.readUInt32LE(cursor + 20);
    const uncompressedSize = zipBuffer.readUInt32LE(cursor + 24);
    const nameLen = zipBuffer.readUInt16LE(cursor + 28);
    const extraLen = zipBuffer.readUInt16LE(cursor + 30);
    const commentLen = zipBuffer.readUInt16LE(cursor + 32);
    const localHeaderOffset = zipBuffer.readUInt32LE(cursor + 42);

    const name = zipBuffer.subarray(cursor + 46, cursor + 46 + nameLen).toString("utf8");
    cursor += 46 + nameLen + extraLen + commentLen;

    if (name.endsWith("/")) continue; // skip directory entries

    // Read local file header to find exact data offset
    if (zipBuffer.readUInt32LE(localHeaderOffset) !== 0x04034b50) {
      throw new Error(`Invalid local file header for ${name}`);
    }
    const localNameLen = zipBuffer.readUInt16LE(localHeaderOffset + 26);
    const localExtraLen = zipBuffer.readUInt16LE(localHeaderOffset + 28);
    const dataStart = localHeaderOffset + 30 + localNameLen + localExtraLen;
    const compressedData = zipBuffer.subarray(dataStart, dataStart + compressedSize);

    entries.push({
      path: name,
      size: uncompressedSize,
      compressionMethod,
      compressedData,
    });
  }

  return entries;
}

function extractEntryBuffer(entry: ZipEntry): Buffer {
  if (entry.compressionMethod === 0) return entry.compressedData;
  if (entry.compressionMethod === 8) return zlib.inflateRawSync(entry.compressedData);
  throw new Error(`Unsupported ZIP compression method ${entry.compressionMethod}`);
}

function isLikelyTextFile(filePath: string): boolean {
  return /\.(csv|json|jsonl|md|txt|yaml|yml|xml|sql|py|ts|js|schema\.json)$/i.test(filePath);
}

export interface FreeSampleArgs {
  id: string;
  path?: string;
  offset?: number;
  max_chars?: number;
}

/**
 * Keyless free-sample fallback: fetches GET /v1/capsules/<id>/sample, verifies
 * SHA-256 against X-Capsule-Sha256 when present, and returns either the file
 * listing or paginated text file content. Requires no account, key, or subscription.
 */
export async function readFreeSampleCapsule(
  args: FreeSampleArgs,
  storeBase = DEFAULT_STORE_BASE
): Promise<{ text: string; parsed?: unknown; isError: boolean }> {
  const safeId = encodeURIComponent(args.id);
  const sampleUrl = `${storeBase.replace(/\/$/, "")}/v1/capsules/${safeId}/sample`;

  const res = await fetch(sampleUrl, {
    headers: { "User-Agent": "noland-context-capsules-plugin/1.0.0" },
  });

  if (!res.ok) {
    return {
      text: JSON.stringify(
        {
          error: "not_a_free_sample",
          capsule_id: args.id,
          message:
            `Capsule "${args.id}" is not a free sample pack (HTTP ${res.status} on /sample). ` +
            `Free sample packs work without an account or subscription (try search_capsules with free_only: true). ` +
            `For paid packs, call buy_capsule to start a one-time Stripe Checkout order or configure your own Noland Context Capsules key.`,
        },
        null,
        2
      ),
      isError: true,
    };
  }

  const zipBuf = Buffer.from(await res.arrayBuffer());
  const actualSha = crypto.createHash("sha256").update(zipBuf).digest("hex");
  const expectedSha = res.headers.get("x-capsule-sha256");

  if (expectedSha && expectedSha.toLowerCase() !== actualSha.toLowerCase()) {
    return {
      text: JSON.stringify(
        {
          error: "checksum_mismatch",
          capsule_id: args.id,
          expected_sha256: expectedSha,
          actual_sha256: actualSha,
        },
        null,
        2
      ),
      isError: true,
    };
  }

  const entries = parseZipEntries(zipBuf);

  if (!args.path) {
    const result = {
      capsule_id: args.id,
      access: "free_sample_keyless",
      sha256: actualSha,
      checksum_verified: Boolean(expectedSha),
      size_bytes: zipBuf.length,
      file_count: entries.length,
      files: entries.map((e) => ({
        path: e.path,
        bytes: e.size,
        text: isLikelyTextFile(e.path),
      })),
    };
    return { text: JSON.stringify(result, null, 2), parsed: result, isError: false };
  }

  const target = entries.find((e) => e.path === args.path || e.path.endsWith(`/${args.path}`));
  if (!target) {
    return {
      text: JSON.stringify(
        {
          error: "file_not_found",
          capsule_id: args.id,
          requested_path: args.path,
          available_files: entries.map((e) => e.path),
        },
        null,
        2
      ),
      isError: true,
    };
  }

  const rawContent = extractEntryBuffer(target).toString("utf8");
  const offset = Math.max(0, args.offset ?? 0);
  const maxChars = Math.min(50000, Math.max(100, args.max_chars ?? 12000));
  const slice = rawContent.slice(offset, offset + maxChars);
  const truncated = offset + slice.length < rawContent.length;

  const result = {
    capsule_id: args.id,
    access: "free_sample_keyless",
    sha256: actualSha,
    path: target.path,
    file_bytes: target.size,
    total_chars: rawContent.length,
    offset,
    returned_chars: slice.length,
    truncated,
    ...(truncated ? { next_offset: offset + slice.length } : {}),
    content: slice,
  };
  return { text: JSON.stringify(result, null, 2), parsed: result, isError: false };
}
