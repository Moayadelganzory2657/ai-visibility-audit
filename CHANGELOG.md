# Changelog

## 0.1.0 — 2026-12-06

Initial public release.

- 11 checks across 7 categories, scored out of 100: robots.txt AI-bot rules for 18 crawlers, live bot-access fetch tests (GPTBot, ClaudeBot, PerplexityBot, Googlebot), llms.txt presence and quality, JSON-LD entity/coverage checks, raw-HTML legibility and question-heading detection, freshness signals (with future-date detection), entity fact density, and meta/language basics including the Arabic `dir=rtl` check.
- Reports in English and Arabic, in text, Markdown and JSON formats.
- `--fail-under` exit gate for CI.
- Zero runtime dependencies (Python ≥ 3.10 standard library only).
- Resilient fetcher: retries transient TLS/proxy failures, detects truncated HTML responses (missing `</html>` or short Content-Length) instead of auditing half a page, and counts `<noscript>` prerendered content as crawler-visible text.
