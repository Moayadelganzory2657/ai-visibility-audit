"""Audit orchestration: fetch a site once, run every check, score it."""

from __future__ import annotations

from dataclasses import dataclass, field
from urllib.parse import urljoin, urlparse

from . import checks
from .fetcher import fetch

CATEGORY_MAX = {
    "crawler_access": 25,
    "llms_txt": 15,
    "structured_data": 20,
    "legibility": 15,
    "freshness": 10,
    "entity_facts": 10,
    "meta_i18n": 5,
}


def band_for(score: float) -> str:
    if score >= 90:
        return "AI-native"
    if score >= 75:
        return "Fully legible"
    if score >= 55:
        return "AI-competitive"
    if score >= 35:
        return "Partially visible"
    return "AI-invisible"


@dataclass
class AuditReport:
    url: str
    score: float
    band: str
    results: list = field(default_factory=list)
    category_scores: dict = field(default_factory=dict)
    error: str | None = None

    def to_dict(self) -> dict:
        return {
            "url": self.url,
            "score": self.score,
            "band": self.band,
            "category_scores": self.category_scores,
            "error": self.error,
            "checks": [
                {
                    "id": r.id, "category": r.category, "status": r.status,
                    "points": r.points, "max_points": r.max_points,
                    "message": r.message, "details": r.details,
                }
                for r in self.results
            ],
        }


def normalize_url(url: str) -> str:
    if not re_scheme(url):
        url = "https://" + url
    return url


def re_scheme(url: str) -> bool:
    return url.startswith(("http://", "https://"))


def run_audit(url: str, timeout: float = 15.0, live_bots: bool = True) -> AuditReport:
    url = normalize_url(url)
    parsed = urlparse(url)
    root = f"{parsed.scheme}://{parsed.netloc}"
    page_path = parsed.path or "/"
    page_url = root + page_path

    home = fetch(page_url, timeout=timeout)
    if home.status is None:
        return AuditReport(url, 0, band_for(0), error=f"Could not fetch the site: {home.error}")
    html = home.body or ""
    docs = checks.extract_jsonld(html)

    robots = fetch(urljoin(root, "/robots.txt"), timeout=timeout)
    llms = fetch(urljoin(root, "/llms.txt"), timeout=timeout)
    llms_full = fetch(urljoin(root, "/llms-full.txt"), timeout=timeout)

    results: list = []
    results += checks.check_robots(robots)
    if live_bots:
        results.append(checks.check_bot_access(page_url, timeout))
    else:  # keep the category denominator stable when live tests are skipped
        results.append(checks.CheckResult(
            "bots.live_access", "crawler_access", "warn", 4.5, 9,
            "Live bot-access test skipped (--no-live-bots); scored neutral", {}))
    results += checks.check_llms(llms, llms_full)
    results += checks.check_schema(html)
    results.append(checks.check_freshness(html, docs, home.headers))
    results += checks.check_content(html, page_url)
    results.append(checks.check_facts(html, docs))
    results.append(checks.check_meta(html))

    cat: dict[str, float] = {}
    for r in results:
        cat[r.category] = cat.get(r.category, 0) + r.points
    score = round(sum(cat.values()), 1)
    return AuditReport(url, score, band_for(score), results,
                         {k: round(v, 1) for k, v in cat.items()})
