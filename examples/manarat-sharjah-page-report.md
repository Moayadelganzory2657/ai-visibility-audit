# AI Visibility Audit: https://manarat-alrowad.com/en/areas/sharjah

**Score: 98.5/100 — Band: AI-native**

## Category scores

- Crawler access (robots.txt + live bot fetch): **25.0/25**
- llms.txt: **15.0/15**
- Structured data (JSON-LD): **20.0/20**
- Content legibility in raw HTML: **15.0/15**
- Freshness signals: **10.0/10**
- Entity fact density: **8.5/10**
- Meta & language basics: **5.0/5**

## Checks

- [PASS] **robots.exists** (6.0/6.0) — robots.txt present
- [PASS] **robots.ai_bots** (10.0/10.0) — No AI crawler is blocked; 14 bots are named explicitly (GPTBot, OAI-SearchBot, ChatGPT-User, ClaudeBot, Claude-SearchBot, Claude-User…) — best practice
- [PASS] **bots.live_access** (9.0/9.0) — Homepage is actually served (HTTP 200, real content) to GPTBot, ClaudeBot, PerplexityBot and Googlebot
- [PASS] **llms.exists** (8.0/8.0) — /llms.txt present and served as text
- [PASS] **llms.quality** (7.0/7.0) — llms.txt quality: 378 words, 21 links, 6 sections
- [PASS] **schema.present** (8.0/8.0) — JSON-LD present (7 blocks, types: BreadcrumbList, FAQPage, LocalBusiness, Organization, Service, WebPage, WebSite)
- [PASS] **schema.entity** (7.0/7.0) — Entity schema (LocalBusiness, Organization) present with address/contact/sameAs facts
- [PASS] **schema.coverage** (5.0/5.0) — Supporting schema: WebSite, WebPage/Article, FAQPage
- [PASS] **freshness.signal** (10.0/10.0) — Freshness signal present, latest 2026-12-01 (5 days ago)
- [PASS] **content.words** (7.0/7.0) — 1,230 words readable in raw HTML — content does not depend on JavaScript to exist
- [PASS] **content.structure** (8.0/8.0) — Structure: 1×H1, 8×H2, 3 question-style headings (Q&A-shaped content is what AI answers quote)
- [PASS] **facts.density** (8.5/10.0) — Entity facts on page: phone, email, address, sameAs profiles — fact-dense pages are what AI engines cite; vague marketing copy is ignored
- [PASS] **meta.basics** (5.0/5.0) — Meta & language: title, meta description, canonical, OpenGraph, lang=en
