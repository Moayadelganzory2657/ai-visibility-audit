"""Tests for competitor comparison — fabricated reports, no network."""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from ai_visibility_audit.audit import AuditReport
from ai_visibility_audit.checks import CheckResult
from ai_visibility_audit.compare import build_comparison, normalize


def _report(url, score, cats, checks):
    results = [CheckResult(cid, "crawler_access", status, 0, 0, "")
               for cid, status in checks.items()]
    return AuditReport(url=url, score=score, band="Fully legible",
                       results=results, category_scores=cats)


MAIN = _report("https://main.example", 82,
               {"crawler_access": 25, "llms_txt": 15, "structured_data": 18.5,
                "legibility": 0, "freshness": 10, "entity_facts": 8.5, "meta_i18n": 5},
               {"robots.ai_bots": "pass", "llms.exists": "pass",
                "schema.present": "pass", "content.words": "fail"})
RIVAL = _report("https://rival.example", 63,
                {"crawler_access": 20, "llms_txt": 0, "structured_data": 12,
                 "legibility": 15, "freshness": 0, "entity_facts": 10, "meta_i18n": 5},
                {"robots.ai_bots": "warn", "llms.exists": "fail",
                 "schema.present": "warn", "content.words": "pass"})


def test_normalize_single():
    n = normalize(MAIN)
    assert n.score == 82
    assert n.categories["llms_txt"] == (15, 15)
    assert n.checks["content.words"] == "fail"


def test_category_deltas():
    comp = build_comparison(MAIN, [RIVAL])
    d = comp.category_deltas(comp.rivals[0])
    assert d["llms_txt"] == -15      # rival has no llms.txt: 0 - 15
    assert d["legibility"] == 15     # rival's raw content beats ours: 15 - 0
    assert d["entity_facts"] == 1.5  # rival is more fact-dense: 10 - 8.5


def test_check_outcomes():
    comp = build_comparison(MAIN, [RIVAL])
    o = comp.check_outcomes(comp.rivals[0])
    assert "llms.exists" in o["wins"] and "robots.ai_bots" in o["wins"]
    assert o["losses"] == ["content.words"]
    assert o["ties"] == []


def test_comparison_dict_shape():
    comp = build_comparison(MAIN, [RIVAL])
    d = comp.to_dict()
    assert d["main"]["url"] == "https://main.example"
    assert d["versus"][0]["score_delta"] == -19
    assert d["versus"][0]["rival"] == "https://rival.example"


def test_fetch_error_propagates():
    bad = AuditReport(url="https://down.example", score=0, band="AI-invisible",
                      results=[], category_scores={}, error="Could not fetch the site: timeout")
    n = normalize(bad)
    assert n.error and "timeout" in n.error
    comp = build_comparison(MAIN, [bad])
    assert comp.to_dict()["rivals"][0]["error"]
