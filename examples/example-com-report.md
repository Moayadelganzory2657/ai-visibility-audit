# AI Visibility Audit: https://example.com

**Score: 28.5/100 — Band: AI-invisible**

## Category scores

- Crawler access (robots.txt + live bot fetch): **17.0/25**
- llms.txt: **0.0/15**
- Structured data (JSON-LD): **0.0/20**
- Content legibility in raw HTML: **0.0/15**
- Freshness signals: **10.0/10**
- Entity fact density: **0.0/10**
- Meta & language basics: **1.5/5**

## Checks

- [WARN] **robots.exists** (3.0/6.0) — robots.txt returned HTTP 404 — crawlers treat a missing file as 'allow all', but explicit rules are safer
- [WARN] **robots.ai_bots** (5.0/10.0) — No AI crawler is blocked, but none is named either — access relies on the wildcard rule alone
- [PASS] **bots.live_access** (9.0/9.0) — Homepage is actually served (HTTP 200, real content) to GPTBot, ClaudeBot, PerplexityBot and Googlebot
- [FAIL] **llms.exists** (0.0/8.0) — /llms.txt missing or not served (HTTP 404) — this file is the map AI engines read first
- [FAIL] **schema.present** (0.0/8.0) — No JSON-LD structured data found — AI engines get no machine-readable facts about the business
- [PASS] **freshness.signal** (10.0/10.0) — Freshness signal present, latest 2026-12-01 (4 days ago)
- [FAIL] **content.words** (0.0/7.0) — Only 27 words in raw HTML — the page is probably JS-rendered or near-empty; crawlers see almost nothing
- [FAIL] **content.structure** (0.0/8.0) — Structure: 0×H1, 0×H2, 0 question-style headings (Q&A-shaped content is what AI answers quote)
- [FAIL] **facts.density** (0.0/10.0) — Entity facts on page: none found — fact-dense pages are what AI engines cite; vague marketing copy is ignored
- [FAIL] **meta.basics** (1.5/5.0) — Meta & language: title

## Fix first

1. **llms.exists** — /llms.txt missing or not served (HTTP 404) — this file is the map AI engines read first
1. **schema.present** — No JSON-LD structured data found — AI engines get no machine-readable facts about the business
1. **content.words** — Only 27 words in raw HTML — the page is probably JS-rendered or near-empty; crawlers see almost nothing
1. **content.structure** — Structure: 0×H1, 0×H2, 0 question-style headings (Q&A-shaped content is what AI answers quote)
1. **facts.density** — Entity facts on page: none found — fact-dense pages are what AI engines cite; vague marketing copy is ignored
1. **meta.basics** — Meta & language: title
1. **robots.exists** — robots.txt returned HTTP 404 — crawlers treat a missing file as 'allow all', but explicit rules are safer
1. **robots.ai_bots** — No AI crawler is blocked, but none is named either — access relies on the wildcard rule alone
