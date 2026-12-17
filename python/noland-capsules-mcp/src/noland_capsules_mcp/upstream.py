"""Stateless Streamable HTTP JSON-RPC 2.0 client for Noland Context Capsules MCP."""

from __future__ import annotations

import json
import re
import time
import urllib.error
import urllib.request
from typing import Any, Callable

from . import DEFAULT_ENDPOINT, SUPPORTED_PROTOCOLS, __version__

TransportFn = Callable[[str, dict[str, str], bytes, float], tuple[int, dict[str, str], str]]


def _default_transport(
    url: str,
    headers: dict[str, str],
    body: bytes,
    timeout: float,
) -> tuple[int, dict[str, str], str]:
    req = urllib.request.Request(url, data=body, headers=headers, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            resp_headers = {k.lower(): v for k, v in resp.headers.items()}
            return resp.status, resp_headers, resp.read().decode("utf-8")
    except urllib.error.HTTPError as exc:
        resp_headers = {k.lower(): v for k, v in exc.headers.items()} if exc.headers else {}
        err_body = ""
        try:
            err_body = exc.read().decode("utf-8", errors="replace")
        except OSError:
            pass
        return exc.code, resp_headers, err_body

_SECRET_RE = re.compile(r"\b(nc[cop]_(?:live|test_)?[a-zA-Z0-9_-]{8,})\b")


def redact_secrets(text: str, extra_secrets: tuple[str, ...] = ()) -> str:
    """Mask any Noland keys/tokens before returning or logging error text."""
    out = _SECRET_RE.sub("[REDACTED_KEY]", text)
    for secret in extra_secrets:
        if secret:
            out = out.replace(secret, "[REDACTED_KEY]")
    return out


class UpstreamError(RuntimeError):
    """Raised when the hosted MCP server cannot be reached or returns an error."""

    def __init__(
        self,
        message: str,
        *,
        status_code: int | None = None,
        retry_after: int | None = None,
        rpc_code: int | None = None,
    ) -> None:
        super().__init__(message)
        self.status_code = status_code
        self.retry_after = retry_after
        self.rpc_code = rpc_code


class UpstreamMcpClient:
    """Zero-dependency stateless Streamable HTTP client for POST /mcp."""

    def __init__(
        self,
        endpoint: str = DEFAULT_ENDPOINT,
        *,
        api_key: str | None = None,
        pass_token: str | None = None,
        timeout: float = 15.0,
        protocol_version: str = SUPPORTED_PROTOCOLS[0],
        max_retry_wait: float = 5.0,
        transport: TransportFn | None = None,
    ) -> None:
        self.endpoint = endpoint.rstrip("/")
        self.api_key = (api_key or "").strip() or None
        self.pass_token = (pass_token or "").strip() or None
        self.timeout = timeout
        self.protocol_version = protocol_version
        self.max_retry_wait = max_retry_wait
        self._transport = transport or _default_transport
        self._next_id = 0

    def _secrets(self) -> tuple[str, ...]:
        return tuple(s for s in (self.api_key, self.pass_token) if s)

    def _headers(self) -> dict[str, str]:
        headers = {
            "Content-Type": "application/json",
            "Accept": "application/json",
            "MCP-Protocol-Version": self.protocol_version,
            "User-Agent": f"noland-capsules-mcp/{__version__}",
        }
        if self.api_key:
            headers["X-Api-Key"] = self.api_key
        if self.pass_token:
            headers["X-Pass-Token"] = self.pass_token
        return headers

    def rpc(self, method: str, params: dict[str, Any] | None = None) -> Any:
        """Send one JSON-RPC 2.0 request over POST /mcp and return its `result`."""
        self._next_id += 1
        payload: dict[str, Any] = {
            "jsonrpc": "2.0",
            "id": self._next_id,
            "method": method,
        }
        if params is not None:
            payload["params"] = params

        body = json.dumps(payload).encode("utf-8")
        retries_remaining = 1

        while True:
            try:
                status, resp_headers, raw = self._transport(
                    self.endpoint,
                    self._headers(),
                    body,
                    self.timeout,
                )
            except urllib.error.URLError as exc:
                reason = redact_secrets(str(exc.reason), self._secrets())
                raise UpstreamError(
                    f"Could not reach {self.endpoint}: {reason}"
                ) from None
            except TimeoutError:
                raise UpstreamError(
                    f"Timed out after {self.timeout:.1f}s contacting {self.endpoint}."
                ) from None

            if 200 <= status < 300:
                return self._parse_rpc_response(raw)

            retry_after = self._parse_retry_after(resp_headers.get("retry-after"))

            if status == 429:
                if retries_remaining > 0 and retry_after is not None and 0 < retry_after <= self.max_retry_wait:
                    retries_remaining -= 1
                    time.sleep(retry_after)
                    continue
                wait_note = f" Retry after {retry_after}s." if retry_after is not None else ""
                raise UpstreamError(
                    f"Rate limit exceeded (HTTP 429).{wait_note}",
                    status_code=429,
                    retry_after=retry_after,
                )

            if status == 401:
                raise UpstreamError(
                    "Authentication rejected by server (HTTP 401). Check NOLAND_API_KEY / NOLAND_PASS_TOKEN.",
                    status_code=401,
                )

            detail = self._extract_error_message(raw)
            safe_detail = redact_secrets(detail, self._secrets())
            raise UpstreamError(
                f"Upstream MCP HTTP {status}: {safe_detail}",
                status_code=status,
            )

    def _parse_rpc_response(self, raw: str) -> Any:
        if not raw.strip():
            return {}
        try:
            data = json.loads(raw)
        except ValueError as exc:
            raise UpstreamError(f"Invalid JSON from upstream MCP server: {exc}") from None
        if not isinstance(data, dict):
            raise UpstreamError("Unexpected non-object JSON-RPC response from upstream MCP server.")
        if "error" in data and isinstance(data["error"], dict):
            err = data["error"]
            code = err.get("code")
            msg = redact_secrets(str(err.get("message") or "RPC error"), self._secrets())
            raise UpstreamError(
                f"Upstream MCP error ({code}): {msg}",
                rpc_code=code if isinstance(code, int) else None,
            )
        return data.get("result")

    @staticmethod
    def _parse_retry_after(value: str | None) -> int | None:
        if not value:
            return None
        try:
            return max(0, int(float(value.strip())))
        except ValueError:
            return None

    @staticmethod
    def _extract_error_message(body: str) -> str:
        if not body.strip():
            return "empty response"
        try:
            parsed = json.loads(body)
            if isinstance(parsed, dict):
                if isinstance(parsed.get("error"), dict) and parsed["error"].get("message"):
                    return str(parsed["error"]["message"])
                if parsed.get("message"):
                    return str(parsed["message"])
                if parsed.get("error"):
                    return str(parsed["error"])
        except ValueError:
            pass
        return body.strip()[:240]

    def initialize(self) -> dict[str, Any]:
        result = self.rpc(
            "initialize",
            {
                "protocolVersion": self.protocol_version,
                "capabilities": {},
                "clientInfo": {"name": "noland-capsules-mcp", "version": __version__},
            },
        )
        return result if isinstance(result, dict) else {}

    def list_tools(self) -> list[dict[str, Any]]:
        result = self.rpc("tools/list")
        if isinstance(result, dict) and isinstance(result.get("tools"), list):
            return [t for t in result["tools"] if isinstance(t, dict)]
        return []

    def list_prompts(self) -> list[dict[str, Any]]:
        result = self.rpc("prompts/list")
        if isinstance(result, dict) and isinstance(result.get("prompts"), list):
            return [p for p in result["prompts"] if isinstance(p, dict)]
        return []

    def get_prompt(self, name: str, arguments: dict[str, Any] | None = None) -> dict[str, Any]:
        params: dict[str, Any] = {"name": name}
        if arguments is not None:
            params["arguments"] = arguments
        result = self.rpc("prompts/get", params)
        if isinstance(result, dict):
            return result
        raise UpstreamError("Unexpected prompts/get response from upstream MCP server.")

    def call_tool(self, name: str, arguments: dict[str, Any] | None = None) -> dict[str, Any]:
        result = self.rpc("tools/call", {"name": name, "arguments": arguments or {}})
        if isinstance(result, dict):
            return result
        return {"content": [{"type": "text", "text": json.dumps(result)}]}

    def ping(self) -> dict[str, Any]:
        result = self.rpc("ping")
        return result if isinstance(result, dict) else {}
