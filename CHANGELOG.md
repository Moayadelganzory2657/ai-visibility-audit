# Changelog

## 0.3.0 — 2026-12-06

- **Competitor comparison (`--compare URL`, repeatable)**: audits your site and each rival with the same mode (single-page or `--site`) and produces a head-to-head report — score table, per-category deltas, and the exact checks a rival beats you on, which is your action list. Works in text/Markdown/JSON, EN + AR.
- Honesty fix: if any site in a comparison could not be fetched, the report flags its 0 as a failed fetch and withholds the verdict instead of presenting a fake win.

## 0.2.0 — 2026-12-06

- **Whole-site audit (`--site`)**: discovers pages from `sitemap.xml` (urlsets and sitemap indexes, one level of recursion, with a tolerant fallback parser for malformed sitemaps) and audits every page up to `--max-pages` (default 20; `--sitemap` overrides discovery). Site score = site-level points (robots + llms.txt + live bots, max 40) + the average page score (schema, legibility, freshness, facts, meta; max 60).
- Site reports (text/Markdown/JSON, EN + AR) list every page weakest-first and call out the pages to fix first; a sitemap URL that returns 404/410 is scored 0 and flagged — dead URLs in a sitemap actively mislead crawlers.
- Internal refactor: page-level and site-level checks are separate runners, so single-page scores are unchanged from 0.1.0.

## 0.1.0 — 2026-12-06

Initial public release.

- 11 checks across 7 categories, scored out of 100: robots.txt AI-bot rules for 18 crawlers, live bot-access fetch tests (GPTBot, ClaudeBot, PerplexityBot, Googlebot), llms.txt presence and quality, JSON-LD entity/coverage checks, raw-HTML legibility and question-heading detection, freshness signals (with future-date detection), entity fact density, and meta/language basics including the Arabic `dir=rtl` check.
- Reports in English and Arabic, in text, Markdown and JSON formats.
- `--fail-under` exit gate for CI.
- Zero runtime dependencies (Python ≥ 3.10 standard library only).
- Resilient fetcher: retries transient TLS/proxy failures, detects truncated HTML responses (missing `</html>` or short Content-Length) instead of auditing half a page, and counts `<noscript>` prerendered content as crawler-visible text.
