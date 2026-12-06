"""Tests for sitemap parsing and site-score aggregation — no network."""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from ai_visibility_audit.audit import PAGE_MAX, SITE_MAX, aggregate_site_score
from ai_visibility_audit.sitemap import is_page_url, parse_sitemap_xml

URLSET = """<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
  <url><loc>https://example.com/</loc></url>
  <url><loc>https://example.com/en/services</loc></url>
  <url><loc>https://example.com/ar/services</loc></url>
</urlset>"""

INDEX = """<?xml version="1.0" encoding="UTF-8"?>
<sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
  <sitemap><loc>https://example.com/sitemap-pages.xml</loc></sitemap>
  <sitemap><loc>https://example.com/sitemap-posts.xml</loc></sitemap>
</sitemapindex>"""

MALFORMED = "<urlset><url><loc>https://example.com/a</loc></url><url><loc>https://example.com/b</loc></url>"


def test_parse_urlset():
    pages, children = parse_sitemap_xml(URLSET)
    assert pages == ["https://example.com/", "https://example.com/en/services",
                     "https://example.com/ar/services"]
    assert children == []


def test_parse_index():
    pages, children = parse_sitemap_xml(INDEX)
    assert pages == []
    assert children == ["https://example.com/sitemap-pages.xml",
                        "https://example.com/sitemap-posts.xml"]


def test_parse_malformed_fallback():
    pages, children = parse_sitemap_xml(MALFORMED)
    assert pages == ["https://example.com/a", "https://example.com/b"]


def test_is_page_url_filters_assets():
    # Manarat's real sitemap mixes .webp asset URLs in with pages.
    assert is_page_url("https://example.com/en/about")
    assert is_page_url("https://example.com/")
    assert not is_page_url("https://example.com/assets/photo-0041.webp")
    assert not is_page_url("https://example.com/files/brochure.pdf")
    assert not is_page_url("https://example.com/app.js")


def test_score_partition_is_100():
    assert SITE_MAX == 40 and PAGE_MAX == 60 and SITE_MAX + PAGE_MAX == 100


def test_aggregate():
    assert aggregate_site_score(40, [60, 60]) == 100
    assert aggregate_site_score(40, [30]) == 70
    assert aggregate_site_score(25, []) == 25  # no pages: site points only
