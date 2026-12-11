"""Generate earned badges (SVG) per subject from real result JSONs.

Badge is shields-style, rendered from committed numbers only:
    membench | recall@5 1.0 · junk 0.0
Zero-dep, deterministic output.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path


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


def main() -> int:
    out_dir = Path(sys.argv[1] if len(sys.argv) > 1 else "site/badges")
    out_dir.mkdir(parents=True, exist_ok=True)
    rows = []
    for path in sorted(Path("results").glob("*.json")):
        try:
            d = json.loads(path.read_text())
        except json.JSONDecodeError:
            continue
        r = d.get("suites", {}).get("recall", {}).get("metrics", {})
        p = d.get("suites", {}).get("pollution", {}).get("metrics", {})
        if "recall_at_5" not in r:
            continue
        svg = badge_svg(d["subject"], r["recall_at_5"], p.get("junk_hit_rate", 0.0),
                        d.get("verified", False))
        (out_dir / f"{d['subject']}.svg").write_text(svg)
        rows.append((d["subject"], r["recall_at_5"], p.get("junk_hit_rate", 0.0),
                     d.get("verified", False)))
        print(f"badge: {d['subject']}")
    print(f"{len(rows)} badges in {out_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
