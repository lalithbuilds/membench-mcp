"""Earned badges (SVG) rendered from committed numbers only.

shields-style, zero-dep, deterministic output. Shared by scripts/make_badges.py
and the `membench badge` subcommand.
"""

from __future__ import annotations


def _text_width(s: str) -> int:
    # rough monospace-ish approximation for shields-like badges
    return max(6, int(len(s) * 6.6) + 12)


def _escape(s: str) -> str:
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def badge_svg(subject: str, recall: float, junk: float, verified: bool) -> str:
    label = f"membench:{_escape(subject)}"
    value = f"recall@5 {recall:g} · junk {junk:g}"
    color = "#4c1" if verified and junk <= 0.05 and recall >= 0.9 else "#9a9a9a" if verified else "#a0a"
    lw, vw = _text_width(label), _text_width(value)
    total = lw + vw
    h = 20
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{total}" height="{h}" role="img" aria-label="{label}: {value}">
<linearGradient id="s" x2="0" y2="100%"><stop offset="0" stop-color="#bbb" stop-opacity=".1"/><stop offset="1" stop-opacity=".1"/></linearGradient>
<clipPath id="r"><rect width="{total}" height="{h}" rx="3" fill="#fff"/></clipPath>
<g clip-path="url(#r)"><rect width="{lw}" height="{h}" fill="#555"/><rect x="{lw}" width="{vw}" height="{h}" fill="{color}"/><rect width="{total}" height="{h}" fill="url(#s)"/></g>
<g fill="#fff" text-anchor="middle" font-family="Verdana,Geneva,DejaVu Sans,sans-serif" font-size="11">
<text x="{lw // 2}" y="14" fill="#010101" fill-opacity=".3">{label}</text>
<text x="{lw // 2}" y="13">{label}</text>
<text x="{lw + vw // 2}" y="14" fill="#010101" fill-opacity=".3">{value}</text>
<text x="{lw + vw // 2}" y="13">{value}</text>
</g></svg>'''


def badge_for_result(res: dict) -> str | None:
    """Build a badge from a result dict; None if it has no recall metrics."""
    r = res.get("suites", {}).get("recall", {}).get("metrics", {})
    p = res.get("suites", {}).get("pollution", {}).get("metrics", {})
    if not isinstance(r.get("recall_at_5"), (int, float)):
        return None
    return badge_svg(res.get("subject", "unknown"), r["recall_at_5"],
                     p.get("junk_hit_rate", 0.0), bool(res.get("verified")))
