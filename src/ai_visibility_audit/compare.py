"""Competitor comparison: normalize single-page and whole-site reports
into one comparable shape, then diff them category by category and
check by check.

The comparison is honest by construction: it compares only what each
server actually served during the same run, and it names the exact
categories where a rival beats you — that list is the action plan.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from .audit import CATEGORY_MAX, AuditReport, SiteAuditReport

STATUS_RANK = {"fail": 0, "warn": 1, "pass": 2}


@dataclass
class NormalizedReport:
    url: str
    score: float
    band: str
    categories: dict  # cat -> (points, max_points)
    checks: dict      # check id -> status
    error: str | None = None

    def to_dict(self) -> dict:
        return {
            "url": self.url, "score": self.score, "band": self.band,
            "error": self.error,
            "categories": {k: {"points": v[0], "max_points": v[1]}
                           for k, v in self.categories.items()},
            "checks": self.checks,
        }


def _status_from_ratio(ratio: float) -> str:
    if ratio >= 0.85:
        return "pass"
    if ratio >= 0.45:
        return "warn"
    return "fail"


def normalize(report) -> NormalizedReport:
    """Accept an AuditReport or a SiteAuditReport."""
    if isinstance(report, SiteAuditReport):
        cats: dict[str, list] = {}
        for cat, pts in report.site_category_scores.items():
            cats[cat] = [pts, CATEGORY_MAX[cat]]
        counted = report.counted_pages
        if counted:
            per_cat: dict[str, list[float]] = {}
            for page in counted:
                pc: dict[str, float] = {}
                for r in page.results:
                    pc[r.category] = pc.get(r.category, 0) + r.points
                for cat, pts in pc.items():
                    per_cat.setdefault(cat, []).append(pts)
            for cat, values in per_cat.items():
                cats[cat] = [round(sum(values) / len(values), 1), CATEGORY_MAX[cat]]
        checks = {r.id: r.status for r in report.site_results}
        # Aggregate page checks by mean points ratio across counted pages.
        agg: dict[str, list[float]] = {}
        for page in counted:
            for r in page.results:
                if r.max_points:
                    agg.setdefault(r.id, []).append(r.points / r.max_points)
        for cid, ratios in agg.items():
            checks[cid] = _status_from_ratio(sum(ratios) / len(ratios))
        return NormalizedReport(report.url, report.score, report.band,
                                {k: (v[0], v[1]) for k, v in cats.items()},
                                checks, report.error)
    # Single-page AuditReport
    cats = {}
    for cat, pts in report.category_scores.items():
        cats[cat] = (pts, CATEGORY_MAX[cat])
    for cat, max_pts in CATEGORY_MAX.items():
        cats.setdefault(cat, (0.0, max_pts))
    checks = {r.id: r.status for r in report.results}
    return NormalizedReport(report.url, report.score, report.band, cats,
                            checks, report.error)


@dataclass
class Comparison:
    main: NormalizedReport
    rivals: list = field(default_factory=list)

    def category_deltas(self, rival: NormalizedReport) -> dict:
        """cat -> rival_points - main_points (positive = rival is ahead)."""
        out = {}
        for cat in CATEGORY_MAX:
            m = self.main.categories.get(cat, (0, 0))[0]
            r = rival.categories.get(cat, (0, 0))[0]
            out[cat] = round(r - m, 1)
        return out

    def check_outcomes(self, rival: NormalizedReport) -> dict:
        """Split shared check ids into wins / losses / ties for the main site."""
        wins, losses, ties = [], [], []
        for cid in sorted(set(self.main.checks) | set(rival.checks)):
            m = self.main.checks.get(cid)
            r = rival.checks.get(cid)
            if m is None or r is None:
                continue
            if STATUS_RANK[m] > STATUS_RANK[r]:
                wins.append(cid)
            elif STATUS_RANK[m] < STATUS_RANK[r]:
                losses.append(cid)
            else:
                ties.append(cid)
        return {"wins": wins, "losses": losses, "ties": ties}

    def to_dict(self) -> dict:
        return {
            "main": self.main.to_dict(),
            "rivals": [r.to_dict() for r in self.rivals],
            "versus": [
                {
                    "rival": r.url,
                    "score_delta": round(r.score - self.main.score, 1),
                    "category_deltas": self.category_deltas(r),
                    "checks": self.check_outcomes(r),
                }
                for r in self.rivals
            ],
        }


def build_comparison(main_report, rival_reports: list) -> Comparison:
    return Comparison(normalize(main_report),
                      [normalize(r) for r in rival_reports])
