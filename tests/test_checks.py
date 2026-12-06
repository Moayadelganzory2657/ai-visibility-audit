"""Unit tests — no network. Run: python -m pytest"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from ai_visibility_audit.audit import band_for
from ai_visibility_audit.checks import (
    bot_blocked,
    check_facts,
    check_freshness,
    check_llms,
    check_meta,
    check_robots,
    check_schema,
    extract_jsonld,
    parse_robots,
    visible_text,
)
from ai_visibility_audit.fetcher import FetchResult

ROBOTS_OK = """
User-agent: *
Allow: /

User-agent: GPTBot
Allow: /

User-agent: ClaudeBot
Allow: /

User-agent: PerplexityBot
Allow: /

User-agent: OAI-SearchBot
Allow: /
"""

ROBOTS_BLOCKING = """
User-agent: GPTBot
Disallow: /

User-agent: *
Allow: /
"""

HTML_GOOD = """<!doctype html>
<html lang="en">
<head>
<title>Example Scaffolding Rental in Sharjah</title>
<meta name="description" content="A factual description of the service that is long enough to be useful for search and AI answers.">
<link rel="canonical" href="https://example.com/">
<meta property="og:title" content="Example">
<script type="application/ld+json">
{"@context":"https://schema.org","@type":"LocalBusiness","name":"Example",
 "telephone":"+971-6-555-1234","email":"info@example.com",
 "address":{"@type":"PostalAddress","addressLocality":"Sharjah"},
 "sameAs":["https://www.linkedin.com/company/example"],
 "openingHours":"Mo-Sa 08:00-18:00",
 "dateModified":"2026-11-20"}
</script>
<script type="application/ld+json">
{"@context":"https://schema.org","@type":"FAQPage","mainEntity":[]}
</script>
</head>
<body>
<h1>Example Scaffolding Rental</h1>
<h2>What is Cup Lock scaffolding?</h2>
<p>Call us on +971 6 555 1234 on Industrial Area Road, Sharjah.</p>
<h2>How much does rental cost?</h2>
<h2>Why choose a certified supplier?</h2>
""" + ("<p>Factual service description with specifications and coverage areas. </p>" * 120) + """
</body></html>"""

LLMS_GOOD = """# Example Company

> One-line factual summary of what the company does and where.

## Services
- [Cup Lock Rental](https://example.com/en/services/cup-lock)
- [Props](https://example.com/en/services/props)

## Areas
- [Sharjah](https://example.com/en/areas/sharjah)
- [Ajman](https://example.com/en/areas/ajman)
- [Dubai](https://example.com/en/areas/dubai)

## Contact
- [Contact](https://example.com/en/contact)
"""


def test_parse_robots_groups():
    groups = parse_robots(ROBOTS_OK)
    assert "gptbot" in groups
    assert not bot_blocked(groups, "GPTBot")
    assert not bot_blocked(groups, "ClaudeBot")


def test_blocked_bot_detected():
    groups = parse_robots(ROBOTS_BLOCKING)
    assert bot_blocked(groups, "GPTBot")
    assert not bot_blocked(groups, "ClaudeBot")


def test_check_robots_pass_and_fail():
    ok = check_robots(FetchResult(url="x", status=200, body=ROBOTS_OK))
    assert any(r.id == "robots.ai_bots" and r.status == "pass" for r in ok)
    bad = check_robots(FetchResult(url="x", status=200, body=ROBOTS_BLOCKING))
    assert any(r.id == "robots.ai_bots" and r.status == "fail" for r in bad)


def test_schema_extraction_and_checks():
    docs = extract_jsonld(HTML_GOOD)
    assert len(docs) == 2
    results = check_schema(HTML_GOOD)
    entity = [r for r in results if r.id == "schema.entity"][0]
    assert entity.status == "pass" and entity.points == 7


def test_freshness_recent_and_future():
    docs = extract_jsonld(HTML_GOOD)
    recent = check_freshness(HTML_GOOD, docs, {})
    assert recent.status == "pass"
    future = check_freshness("", [{"dateModified": "2999-01-01"}], {})
    assert future.status == "warn"  # future dates are called out, never rewarded


def test_facts_density():
    docs = extract_jsonld(HTML_GOOD)
    r = check_facts(HTML_GOOD, docs)
    assert r.status == "pass"
    assert "phone" in r.details["found"] and "address" in r.details["found"]


def test_llms_quality():
    good = check_llms(FetchResult(url="x", status=200, body=LLMS_GOOD), None)
    q = [r for r in good if r.id == "llms.quality"][0]
    assert q.status == "pass"
    missing = check_llms(FetchResult(url="x", status=404, body=""), None)
    assert missing[0].status == "fail"


def test_meta_and_text():
    r = check_meta(HTML_GOOD)
    assert r.status == "pass"
    assert "Example Scaffolding Rental" in visible_text(HTML_GOOD)


def test_schema_type_as_list_does_not_crash():
    # Real sites (e.g. manarat-alrowad.com) emit "@type": ["Organization", ...]
    html = ('<script type="application/ld+json">'
            '{"@type":["LocalBusiness","Organization"],"name":"X",'
            '"telephone":"+971-6-555-1234"}</script>')
    results = check_schema(html)
    entity = [r for r in results if r.id == "schema.entity"][0]
    assert entity.status == "pass"


def test_noscript_content_counts_as_visible():
    # Crawlers that don't run JS read <noscript>; prerendered summaries live there.
    html = "<html><body><noscript><p>Prerendered factual summary for crawlers.</p></noscript></body></html>"
    assert "Prerendered factual summary" in visible_text(html)


def test_dir_rtl_detected_for_arabic_pages():
    html = ('<html lang="ar" dir="rtl"><head><title>عنوان عربي طويل بما يكفي للفحص</title>'
            '<meta name="description" content="' + "وصف عربي " * 12 + '"></head>'
            "<body>" + "<p>نص عربي عن تأجير السقالات في الشارقة والإمارات </p>" * 30 + "</body></html>")
    r = check_meta(html)
    assert not any("dir=rtl" in f and "WARNING" in f for f in r.details["found"])


def test_bands():
    assert band_for(95) == "AI-native"
    assert band_for(80) == "Fully legible"
    assert band_for(10) == "AI-invisible"
