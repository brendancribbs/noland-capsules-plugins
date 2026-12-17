"""Freshness-aware local disk cache for Noland Context Capsules MCP responses."""

from __future__ import annotations

import hashlib
import json
import os
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

# Default TTLs (in seconds) per tool/method. Unlisted tools are never cached.
DEFAULT_TTLS: dict[str, int] = {
    "tools/list": 3600,         # 1 hour
    "prompts/list": 3600,       # 1 hour
    "search_capsules": 900,     # 15 minutes
    "preview_capsule": 21600,   # 6 hours (also hard-expired by valid_until)
    "check_traps": 1800,        # 30 minutes
    "preflight_project": 1800,  # 30 minutes
}

NEVER_CACHE: frozenset[str] = frozenset({
    "buy_capsule",
    "report_capsule_outcome",
    "request_capsule",
    "report_hallucination",
    "check_capsule_rows",
})


def default_cache_dir() -> Path:
    env_dir = os.environ.get("NOLAND_CACHE_DIR", "").strip()
    if env_dir:
        return Path(env_dir).expanduser()
    return Path.home() / ".cache" / "noland-capsules"


def today_utc_iso() -> str:
    return datetime.now(timezone.utc).date().isoformat()


def is_valid_until_expired(valid_until: str | None, today_iso: str | None = None) -> bool:
    """Return True when valid_until (YYYY-MM-DD) is today or earlier (UTC)."""
    if not valid_until or not isinstance(valid_until, str):
        return False
    cleaned = valid_until.strip()
    if len(cleaned) < 10:
        return False
    date_part = cleaned[:10]
    today = today_iso or today_utc_iso()
    return date_part <= today


def extract_valid_until(tool_result: dict[str, Any]) -> str | None:
    """Inspect a JSON text MCP ToolResult for a top-level `valid_until` string."""
    content = tool_result.get("content")
    if not isinstance(content, list):
        return None
    for block in content:
        if not isinstance(block, dict) or block.get("type") != "text":
            continue
        raw = block.get("text")
        if not isinstance(raw, str):
            continue
        try:
            parsed = json.loads(raw)
        except (ValueError, TypeError):
            continue
        if isinstance(parsed, dict):
            vu = parsed.get("valid_until")
            if isinstance(vu, str) and len(vu) >= 10:
                return vu[:10]
    return None


def auth_fingerprint(api_key: str | None, pass_token: str | None) -> str:
    """Return a one-way hash of credentials so cache partitions never store secrets."""
    if not api_key and not pass_token:
        return "anonymous"
    h = hashlib.sha256()
    h.update((api_key or "").encode("utf-8"))
    h.update(b"\x00")
    h.update((pass_token or "").encode("utf-8"))
    return f"auth_{h.hexdigest()[:16]}"


class DiskCache:
    """Atomic, freshness-aware JSON disk cache."""

    def __init__(
        self,
        cache_dir: Path | None = None,
        enabled: bool = True,
        ttls: dict[str, int] | None = None,
    ) -> None:
        self.cache_dir = (cache_dir or default_cache_dir()).expanduser()
        self.enabled = enabled
        self.ttls = dict(DEFAULT_TTLS)
        if ttls:
            self.ttls.update(ttls)

    def ttl_for(self, namespace: str) -> int | None:
        if namespace in NEVER_CACHE:
            return None
        return self.ttls.get(namespace)

    def _entry_path(
        self,
        endpoint: str,
        namespace: str,
        key_data: Any,
        auth_id: str,
    ) -> Path:
        canonical = json.dumps(
            {
                "endpoint": endpoint,
                "namespace": namespace,
                "auth": auth_id,
                "key": key_data,
            },
            sort_keys=True,
            separators=(",", ":"),
        )
        digest = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
        safe_ns = "".join(c if c.isalnum() or c in ("-", "_") else "_" for c in namespace)[:40]
        return self.cache_dir / f"{safe_ns}_{digest}.json"

    def get(
        self,
        endpoint: str,
        namespace: str,
        key_data: Any,
        auth_id: str = "anonymous",
        *,
        allow_stale_ttl: bool = False,
        now: float | None = None,
        today_iso: str | None = None,
    ) -> Any | None:
        if not self.enabled or self.ttl_for(namespace) is None:
            return None
        path = self._entry_path(endpoint, namespace, key_data, auth_id)
        if not path.is_file():
            return None
        try:
            envelope = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return None
        if not isinstance(envelope, dict):
            return None

        # Hard rule: never serve a capsule preview whose valid_until has expired, even offline.
        if is_valid_until_expired(envelope.get("valid_until"), today_iso=today_iso):
            return None

        if not allow_stale_ttl:
            cached_at = envelope.get("cached_at")
            ttl = envelope.get("ttl_seconds")
            current = time.time() if now is None else now
            if not isinstance(cached_at, (int, float)) or not isinstance(ttl, (int, float)):
                return None
            if (current - cached_at) > ttl:
                return None

        return envelope.get("payload")

    def set(
        self,
        endpoint: str,
        namespace: str,
        key_data: Any,
        payload: Any,
        auth_id: str = "anonymous",
        *,
        valid_until: str | None = None,
        now: float | None = None,
    ) -> bool:
        if not self.enabled:
            return False
        ttl = self.ttl_for(namespace)
        if ttl is None:
            return False
        if isinstance(payload, dict) and payload.get("isError") is True:
            return False
        if valid_until is None and isinstance(payload, dict):
            valid_until = extract_valid_until(payload)
        if is_valid_until_expired(valid_until):
            return False

        self.cache_dir.mkdir(parents=True, exist_ok=True)
        path = self._entry_path(endpoint, namespace, key_data, auth_id)
        envelope = {
            "version": 1,
            "namespace": namespace,
            "cached_at": time.time() if now is None else now,
            "ttl_seconds": ttl,
            "valid_until": valid_until,
            "payload": payload,
        }
        serialized = json.dumps(envelope, separators=(",", ":"))
        tmp_path: str | None = None
        try:
            with tempfile.NamedTemporaryFile(
                mode="w",
                encoding="utf-8",
                dir=str(self.cache_dir),
                prefix=".tmp_",
                suffix=".json",
                delete=False,
            ) as fh:
                tmp_path = fh.name
                fh.write(serialized)
            os.replace(tmp_path, path)
            return True
        except OSError:
            if tmp_path:
                try:
                    os.unlink(tmp_path)
                except OSError:
                    pass
            return False

    def clear(self) -> int:
        """Delete cached JSON entries and return how many files were removed."""
        if not self.cache_dir.is_dir():
            return 0
        removed = 0
        for item in self.cache_dir.glob("*.json"):
            try:
                item.unlink()
                removed += 1
            except OSError:
                pass
        return removed
