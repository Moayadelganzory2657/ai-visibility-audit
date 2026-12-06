"""Human-readable reports in English and Arabic (Markdown + plain text)."""

from __future__ import annotations

import json

from .audit import AuditReport, CATEGORY_MAX

LABELS = {
    "en": {
        "title": "AI Visibility Audit",
        "score": "Score",
        "band": "Band",
        "categories": "Category scores",
        "checks": "Checks",
        "fix_first": "Fix first",
        "cat": {
            "crawler_access": "Crawler access (robots.txt + live bot fetch)",
            "llms_txt": "llms.txt",
            "structured_data": "Structured data (JSON-LD)",
            "legibility": "Content legibility in raw HTML",
            "freshness": "Freshness signals",
            "entity_facts": "Entity fact density",
            "meta_i18n": "Meta & language basics",
        },
        "icon": {"pass": "PASS", "warn": "WARN", "fail": "FAIL"},
    },
    "ar": {
        "title": "فحص الظهور في إجابات الذكاء الاصطناعي",
        "score": "الدرجة",
        "band": "التصنيف",
        "categories": "درجات الأقسام",
        "checks": "الفحوصات",
        "fix_first": "أصلح أولًا",
        "cat": {
            "crawler_access": "وصول الزواحف (robots.txt + تجربة حية ببوتات الذكاء الاصطناعي)",
            "llms_txt": "ملف llms.txt",
            "structured_data": "البيانات المنظمة (JSON-LD)",
            "legibility": "قابلية قراءة المحتوى في HTML الخام",
            "freshness": "إشارات حداثة المحتوى",
            "entity_facts": "كثافة حقائق الكيان (هاتف/عنوان/حسابات)",
            "meta_i18n": "أساسيات الميتا واللغة",
        },
        "icon": {"pass": "ناجح", "warn": "تحذير", "fail": "فاشل"},
    },
}


def _labels(lang: str) -> dict:
    return LABELS.get(lang, LABELS["en"])


def to_json(report: AuditReport) -> str:
    return json.dumps(report.to_dict(), indent=2, ensure_ascii=False)


def to_markdown(report: AuditReport, lang: str = "en") -> str:
    L = _labels(lang)
    lines = [f"# {L['title']}: {report.url}", "",
             f"**{L['score']}: {report.score}/100 — {L['band']}: {report.band}**", ""]
    if report.error:
        lines += [f"> {report.error}", ""]
        return "\n".join(lines)
    lines += [f"## {L['categories']}", ""]
    for cat, max_pts in CATEGORY_MAX.items():
        got = report.category_scores.get(cat, 0)
        lines.append(f"- {L['cat'][cat]}: **{got}/{max_pts}**")
    lines += ["", f"## {L['checks']}", ""]
    for r in report.results:
        lines.append(f"- [{L['icon'][r.status]}] **{r.id}** ({r.points}/{r.max_points}) — {r.message}")
    fails = [r for r in report.results if r.status == "fail"]
    warns = [r for r in report.results if r.status == "warn"]
    if fails or warns:
        lines += ["", f"## {L['fix_first']}", ""]
        for r in fails + warns:
            lines.append(f"1. **{r.id}** — {r.message}")
    return "\n".join(lines) + "\n"


def to_text(report: AuditReport, lang: str = "en") -> str:
    md = to_markdown(report, lang)
    return md.replace("# ", "").replace("## ", "").replace("**", "")
