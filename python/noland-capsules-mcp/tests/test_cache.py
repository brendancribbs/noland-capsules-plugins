"""Tests for freshness-aware DiskCache."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from noland_capsules_mcp.cache import DiskCache, auth_fingerprint, extract_valid_until, is_valid_until_expired


class TestCache(unittest.TestCase):
    def test_valid_until_expiry_boundaries(self) -> None:
        self.assertTrue(is_valid_until_expired("2026-12-16", today_iso="2026-12-16"))
        self.assertTrue(is_valid_until_expired("2026-12-15", today_iso="2026-12-16"))
        self.assertFalse(is_valid_until_expired("2026-12-17", today_iso="2026-12-16"))
        self.assertFalse(is_valid_until_expired(None, today_iso="2026-12-16"))

    def test_extract_valid_until_from_tool_result(self) -> None:
        payload = {"content": [{"type": "text", "text": json.dumps({"id": "demo", "valid_until": "2027-01-15"})}]}
        self.assertEqual(extract_valid_until(payload), "2027-01-15")

    def test_ttl_and_valid_until_invalidation(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            cache = DiskCache(cache_dir=Path(tmp))
            ep = "https://capsules.nolandsoftwarellc.com/mcp"
            result = {
                "content": [
                    {"type": "text", "text": json.dumps({"id": "stripe", "valid_until": "2026-12-20"})}
                ]
            }
            stored = cache.set(ep, "preview_capsule", {"id": "stripe"}, result, now=1000.0)
            self.assertTrue(stored)

            # Fresh TTL and before valid_until -> hit
            hit = cache.get(ep, "preview_capsule", {"id": "stripe"}, now=1100.0, today_iso="2026-12-16")
            self.assertEqual(hit, result)

            # Expired TTL -> miss unless allow_stale_ttl=True
            self.assertIsNone(cache.get(ep, "preview_capsule", {"id": "stripe"}, now=1000.0 + 30000.0, today_iso="2026-12-16"))
            self.assertEqual(
                cache.get(ep, "preview_capsule", {"id": "stripe"}, now=1000.0 + 30000.0, today_iso="2026-12-16", allow_stale_ttl=True),
                result,
            )

            # Expired valid_until -> hard miss EVEN with allow_stale_ttl=True
            self.assertIsNone(
                cache.get(ep, "preview_capsule", {"id": "stripe"}, now=1100.0, today_iso="2026-12-20", allow_stale_ttl=True)
            )

    def test_never_caches_sensitive_or_error_results(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            cache = DiskCache(cache_dir=Path(tmp))
            ep = "https://capsules.nolandsoftwarellc.com/mcp"
            self.assertFalse(cache.set(ep, "buy_capsule", {"id": "stripe"}, {"content": []}))
            self.assertFalse(cache.set(ep, "report_capsule_outcome", {"order_id": "ord_1"}, {"content": []}))
            self.assertFalse(
                cache.set(ep, "preview_capsule", {"id": "bad"}, {"content": [{"type": "text", "text": "err"}], "isError": True})
            )

    def test_auth_fingerprint_never_stores_raw_key(self) -> None:
        secret = "ncc_live_" + "a" * 64
        fp = auth_fingerprint(secret, None)
        self.assertNotIn(secret, fp)
        self.assertNotIn("ncc_live", fp)
        self.assertTrue(fp.startswith("auth_"))
        self.assertEqual(auth_fingerprint(None, None), "anonymous")


if __name__ == "__main__":
    unittest.main()
