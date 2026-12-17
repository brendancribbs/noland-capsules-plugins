"""Safe in-memory integrity and freshness verifier for downloaded Context Capsule ZIP files."""

from __future__ import annotations

import csv
import hashlib
import io
import json
import re
import zipfile
from collections import Counter
from pathlib import Path
from typing import Any

from .cache import is_valid_until_expired, today_utc_iso

_SHA256_RE = re.compile(r"^[a-fA-F0-9]{64}$")

VERIFY_LOCAL_CAPSULE_TOOL: dict[str, Any] = {
    "name": "verify_local_capsule",
    "title": "Verify a downloaded Context Capsule ZIP",
    "description": (
        "Verify a local Noland Context Capsule .zip file before reading its data: computes SHA-256 "
        "(and checks expected_sha256 if provided), reads manifest.json and USAGE_POLICY.json in memory "
        "without extracting to disk, checks valid_until against today (UTC), and summarizes data/*.csv "
        "files and verification_status counts."
    ),
    "inputSchema": {
        "type": "object",
        "additionalProperties": False,
        "required": ["zip_path"],
        "properties": {
            "zip_path": {
                "type": "string",
                "minLength": 1,
                "maxLength": 500,
                "description": "Local filesystem path to the downloaded capsule .zip archive.",
            },
            "expected_sha256": {
                "type": "string",
                "pattern": "^[a-fA-F0-9]{64}$",
                "description": "Optional 64-character hex SHA-256 from the order receipt or catalog manifest.",
            },
        },
    },
    "annotations": {
        "readOnlyHint": True,
        "destructiveHint": False,
        "idempotentHint": True,
        "openWorldHint": False,
    },
}


def compute_file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as fh:
        while True:
            chunk = fh.read(65536)
            if not chunk:
                break
            digest.update(chunk)
    return digest.hexdigest()


def _is_unsafe_zip_member(name: str) -> bool:
    normalized = name.replace("\\", "/")
    if normalized.startswith("/") or re.match(r"^[a-zA-Z]:", normalized):
        return True
    parts = normalized.split("/")
    return any(part == ".." for part in parts)


def _find_member(names: list[str], filename: str) -> str | None:
    """Locate a file at archive root or one level under a versioned prefix."""
    candidates: list[str] = []
    for name in names:
        clean = name.replace("\\", "/").strip("/")
        parts = clean.split("/")
        if parts[-1] == filename and len(parts) <= 2:
            candidates.append(name)
    candidates.sort(key=lambda s: (s.count("/"), s))
    return candidates[0] if candidates else None


def verify_local_capsule(
    zip_path: str,
    expected_sha256: str | None = None,
    *,
    today_iso: str | None = None,
) -> dict[str, Any]:
    """Verify a local capsule archive and return a concise JSON-serializable report."""
    path = Path(zip_path).expanduser()
    if not path.exists():
        return {"ok": False, "error": f"File not found: {zip_path}"}
    if not path.is_file():
        return {"ok": False, "error": f"Path is not a file: {zip_path}"}

    actual_sha = compute_file_sha256(path)
    checksum_matched: bool | None = None
    if expected_sha256 is not None and expected_sha256.strip():
        want = expected_sha256.strip().lower()
        if not _SHA256_RE.match(want):
            return {
                "ok": False,
                "error": "expected_sha256 must be a 64-character hexadecimal SHA-256 string.",
            }
        checksum_matched = actual_sha == want
        if not checksum_matched:
            return {
                "ok": False,
                "safe_to_use": False,
                "checksum_matched": False,
                "actual_sha256": actual_sha,
                "expected_sha256": want,
                "error": "SHA-256 mismatch. Stop and do not query this archive; report the outcome if this is a paid order.",
            }

    try:
        zf = zipfile.ZipFile(path, "r")
    except zipfile.BadZipFile:
        return {
            "ok": False,
            "safe_to_use": False,
            "actual_sha256": actual_sha,
            "checksum_matched": checksum_matched,
            "error": "Archive is not a valid ZIP file.",
        }

    with zf:
        names = zf.namelist()
        unsafe_paths = [n for n in names if _is_unsafe_zip_member(n)]
        if unsafe_paths:
            return {
                "ok": False,
                "safe_to_use": False,
                "actual_sha256": actual_sha,
                "checksum_matched": checksum_matched,
                "unsafe_paths": unsafe_paths[:10],
                "error": "Archive contains unsafe path traversal entries; do not extract.",
            }

        manifest_name = _find_member(names, "manifest.json")
        if not manifest_name:
            return {
                "ok": False,
                "safe_to_use": False,
                "actual_sha256": actual_sha,
                "checksum_matched": checksum_matched,
                "error": "manifest.json not found in archive.",
            }

        try:
            manifest = json.loads(zf.read(manifest_name).decode("utf-8"))
        except (ValueError, UnicodeDecodeError) as exc:
            return {
                "ok": False,
                "safe_to_use": False,
                "actual_sha256": actual_sha,
                "checksum_matched": checksum_matched,
                "error": f"Failed to parse manifest.json: {exc}",
            }

        today = today_iso or today_utc_iso()
        valid_until = manifest.get("valid_until")
        expired = is_valid_until_expired(valid_until, today_iso=today)

        usage_policy: dict[str, Any] | None = None
        policy_name = _find_member(names, "USAGE_POLICY.json")
        if policy_name:
            try:
                raw_policy = json.loads(zf.read(policy_name).decode("utf-8"))
                if isinstance(raw_policy, dict):
                    usage_policy = {
                        k: raw_policy[k]
                        for k in ("license", "allowed_use", "redistribution", "not_advice", "warnings")
                        if k in raw_policy
                    } or {"present": True}
            except (ValueError, UnicodeDecodeError):
                usage_policy = {"present": True, "parse_error": True}

        # Summarize data/*.csv files safely in-memory.
        manifest_prefix = manifest_name.rsplit("manifest.json", 1)[0]
        csv_summaries: list[dict[str, Any]] = []
        for member in sorted(names):
            clean = member.replace("\\", "/")
            if not clean.startswith(manifest_prefix):
                continue
            rel = clean[len(manifest_prefix):]
            if not (rel.startswith("data/") and rel.endswith(".csv")):
                continue
            try:
                text_data = zf.read(member).decode("utf-8-sig", errors="replace")
                reader = csv.DictReader(io.StringIO(text_data))
                columns = list(reader.fieldnames or [])
                row_count = 0
                status_counts: Counter[str] = Counter()
                for row in reader:
                    row_count += 1
                    st = (row.get("verification_status") or "").strip().upper()
                    if st:
                        status_counts[st] += 1
                summary: dict[str, Any] = {
                    "file": rel,
                    "rows": row_count,
                    "columns": columns[:20],
                }
                if status_counts:
                    summary["verification_status_counts"] = dict(status_counts)
                csv_summaries.append(summary)
            except Exception as exc:  # noqa: BLE001
                csv_summaries.append({"file": rel, "error": str(exc)})

        warnings: list[str] = []
        if expired:
            warnings.append(
                f"Capsule expired (valid_until={valid_until} <= {today} UTC). Do not treat rows as current."
            )
        if checksum_matched is None:
            warnings.append(
                "No expected_sha256 was provided; compare actual_sha256 against your order receipt or catalog manifest."
            )

        return {
            "ok": True,
            "safe_to_use": not expired and (checksum_matched is not False),
            "capsule_id": manifest.get("id") or manifest.get("capsule_id"),
            "version": manifest.get("version"),
            "capsule_standard": manifest.get("capsule_standard"),
            "verified_at": manifest.get("verified_at"),
            "valid_until": valid_until,
            "recommended_refresh_days": manifest.get("recommended_refresh_days"),
            "expired": expired,
            "checked_on_utc": today,
            "actual_sha256": actual_sha,
            "checksum_matched": checksum_matched,
            "license": manifest.get("license"),
            "usage_policy": usage_policy,
            "data_files": csv_summaries,
            "warnings": warnings,
            "rules_reminder": (
                "Honor verification_status (VERIFIED/PARTIAL/UNVERIFIED). Never coerce UNKNOWN, "
                "NOT_APPLICABLE, or UNVERIFIED cells to 0, free, or allowed. Cite source_url and verified_at."
            ),
        }
