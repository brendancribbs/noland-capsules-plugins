"""Tests for safe in-memory local Context Capsule ZIP verifier."""

from __future__ import annotations

import hashlib
import json
import tempfile
import unittest
import zipfile
from pathlib import Path

from noland_capsules_mcp.verifier import verify_local_capsule


def _build_capsule_zip(
    dest: Path,
    *,
    prefix: str = "demo_v1.0.0/",
    valid_until: str = "2027-06-01",
    unsafe_member: str | None = None,
) -> str:
    manifest = {
        "id": "demo-capsule",
        "version": "1.0.0",
        "capsule_standard": "capsule-standard-1.1",
        "verified_at": "2026-12-15",
        "valid_until": valid_until,
        "recommended_refresh_days": 30,
        "license": "Noland-Commercial-Use-1.0",
    }
    usage = {
        "license": "Noland-Commercial-Use-1.0",
        "redistribution": "not_allowed",
        "not_advice": True,
    }
    csv_body = (
        "row_id,provider,price_usd,verification_status,verified_at,source_url\n"
        "r1,Alpha,10,VERIFIED,2026-12-15,https://example.com/a\n"
        "r2,Beta,UNKNOWN,PARTIAL,2026-12-15,https://example.com/b\n"
    )
    with zipfile.ZipFile(dest, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr(f"{prefix}manifest.json", json.dumps(manifest))
        zf.writestr(f"{prefix}USAGE_POLICY.json", json.dumps(usage))
        zf.writestr(f"{prefix}data/rates.csv", csv_body)
        if unsafe_member:
            zf.writestr(unsafe_member, "evil")
    return hashlib.sha256(dest.read_bytes()).hexdigest()


class TestVerifier(unittest.TestCase):
    def test_valid_capsule_passes_checksum_and_freshness(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            zpath = Path(tmp) / "demo.zip"
            sha = _build_capsule_zip(zpath, valid_until="2027-06-01")

            report = verify_local_capsule(str(zpath), expected_sha256=sha, today_iso="2026-12-16")
            self.assertTrue(report["ok"])
            self.assertTrue(report["safe_to_use"])
            self.assertTrue(report["checksum_matched"])
            self.assertFalse(report["expired"])
            self.assertEqual(report["capsule_id"], "demo-capsule")
            self.assertEqual(len(report["data_files"]), 1)
            self.assertEqual(report["data_files"][0]["rows"], 2)
            self.assertEqual(
                report["data_files"][0]["verification_status_counts"],
                {"VERIFIED": 1, "PARTIAL": 1},
            )

    def test_checksum_mismatch_stops_immediately(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            zpath = Path(tmp) / "demo.zip"
            _build_capsule_zip(zpath)
            wrong = "0" * 64
            report = verify_local_capsule(str(zpath), expected_sha256=wrong, today_iso="2026-12-16")
            self.assertFalse(report["ok"])
            self.assertFalse(report["safe_to_use"])
            self.assertFalse(report["checksum_matched"])
            self.assertNotIn("data_files", report)

    def test_expired_capsule_flagged_unsafe(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            zpath = Path(tmp) / "expired.zip"
            sha = _build_capsule_zip(zpath, valid_until="2026-12-16")
            report = verify_local_capsule(str(zpath), expected_sha256=sha, today_iso="2026-12-16")
            self.assertTrue(report["ok"])
            self.assertTrue(report["expired"])
            self.assertFalse(report["safe_to_use"])

    def test_zip_slip_archive_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            zpath = Path(tmp) / "bad.zip"
            _build_capsule_zip(zpath, unsafe_member="../escape.txt")
            report = verify_local_capsule(str(zpath), today_iso="2026-12-16")
            self.assertFalse(report["ok"])
            self.assertFalse(report["safe_to_use"])
            self.assertIn("unsafe_paths", report)


if __name__ == "__main__":
    unittest.main()
