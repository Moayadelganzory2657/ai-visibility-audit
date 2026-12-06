"""Minimal stdlib HTTP fetcher. No third-party dependencies, ever."""

from __future__ import annotations

import gzip
import http.client
import ssl
import time
import urllib.error
import urllib.request
import zlib
from dataclasses import dataclass, field

DEFAULT_UA = "ai-visibility-audit/0.1 (+https://github.com/Moayadelganzory2657/ai-visibility-audit)"


@dataclass
class FetchResult:
    url: str
    status: int | None = None
    headers: dict = field(default_factory=dict)
    body: str = ""
    error: str | None = None

    @property
    def ok(self) -> bool:
        return self.status is not None and 200 <= self.status < 300


def _read_body(resp, limit: int) -> bytes:
    """Read a response body, tolerating proxies that truncate the stream
    (http.client.IncompleteRead still carries the partial body)."""
    try:
        return resp.read(limit)
    except http.client.IncompleteRead as e:
        return e.partial or b""


def _fetch_once(url: str, user_agent: str, timeout: float) -> FetchResult:
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": user_agent,
            "Accept": "text/html,text/plain,application/xml,*/*",
            "Accept-Language": "en,ar;q=0.8",
            # Compressed bodies are far less likely to be truncated by
            # intermediaries, and a cut gzip stream fails loudly on
            # decompression instead of silently yielding half a page.
            "Accept-Encoding": "gzip, deflate",
        },
    )
    ctx = ssl.create_default_context()
    try:
        with urllib.request.urlopen(req, timeout=timeout, context=ctx) as resp:
            raw = _read_body(resp, 2_000_000)
            headers = {k.lower(): v for k, v in resp.headers.items()}
            encoding = headers.get("content-encoding", "").lower()
            if "gzip" in encoding or "deflate" in encoding:
                try:
                    raw = gzip.decompress(raw) if "gzip" in encoding else zlib.decompress(raw)
                except Exception:
                    # Cut or corrupt compressed stream: fail loudly so the
                    # retry loop runs, instead of auditing garbage bytes.
                    raise http.client.IncompleteRead(b"", 0)
                headers.pop("content-length", None)  # now refers to compressed size
            declared = headers.get("content-length")
            if declared and declared.isdigit() and len(raw) < int(declared):
                # Truncated stream (some proxies cut long responses short):
                # signal the retry loop instead of auditing half a page.
                raise http.client.IncompleteRead(raw, int(declared) - len(raw))
            if b"<html" in raw[:1000].lower() and b"</html>" not in raw.lower():
                # Chunked responses carry no Content-Length; a missing
                # closing </html> is the reliable truncation signal there.
                raise http.client.IncompleteRead(raw, 0)
            charset = resp.headers.get_content_charset() or "utf-8"
            return FetchResult(
                url=url,
                status=resp.status,
                headers=headers,
                body=raw.decode(charset, errors="replace"),
            )
    except urllib.error.HTTPError as e:  # 4xx/5xx still carry a body worth auditing
        try:
            raw = _read_body(e, 500_000)
            body = raw.decode("utf-8", errors="replace")
        except Exception:
            body = ""
        return FetchResult(
            url=url,
            status=e.code,
            headers={k.lower(): v for k, v in (e.headers.items() if e.headers else [])},
            body=body,
            error=f"HTTP {e.code}",
        )


def fetch(url: str, user_agent: str = DEFAULT_UA, timeout: float = 15.0) -> FetchResult:
    """Fetch a URL, following redirects, returning body text even on HTTP errors.

    Retries (up to 5 attempts) on transient transport errors — TLS handshake
    timeouts, resets, and streams truncated by intermediaries (a common
    chunked-response failure where the terminating chunk never arrives).
    Real-world CDNs and proxies flake often enough that a single attempt
    would produce false 'site unreachable' verdicts.
    """
    last_error: str | None = None
    best_partial: bytes = b""
    for attempt in range(5):
        try:
            result = _fetch_once(url, user_agent, timeout)
            if result.status is not None:
                if result.ok and len(result.body) < 200:
                    # An intermediary returned an empty/tiny 200 — that is a
                    # transport failure, not a real page. Retry, don't audit it.
                    last_error = f"suspiciously small response ({len(result.body)} bytes)"
                    if attempt < 4:
                        time.sleep(0.8)
                    continue
                return result
            last_error = result.error
        except http.client.IncompleteRead as e:
            if e.partial and len(e.partial) > len(best_partial):
                best_partial = e.partial
            last_error = "IncompleteRead: response truncated by an intermediary"
        except Exception as e:  # DNS, TLS, timeout, ...
            last_error = f"{type(e).__name__}: {e}"
        if attempt < 4:
            time.sleep(0.8)
    if best_partial:
        # A truncated page is still more truthful than no page — audit it,
        # but say so in the error field so reports can flag the caveat.
        return FetchResult(url=url, status=200, body=best_partial.decode("utf-8", errors="replace"),
                           error="response truncated; audit ran on a partial body")
    return FetchResult(url=url, status=None, error=last_error)
