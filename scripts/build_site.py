"""Build the GitHub Pages site: leaderboard.md + README -> index.html.

Stdlib-only, minimal markdown subset: headings, tables, paragraphs, links,
fenced-code blocks, list items, bold/italics/inline code.
"""

from __future__ import annotations

import html
import re
import sys
from pathlib import Path

CSS = """
body{font-family:-apple-system,'Segoe UI',Roboto,sans-serif;max-width:960px;margin:40px auto;
padding:0 20px;line-height:1.55;color:#1a1a2e;background:#fafafa}
h1{border-bottom:3px solid #4f46e5;padding-bottom:8px}
h2{color:#4f46e5;margin-top:2em}
table{border-collapse:collapse;width:100%;margin:1em 0;background:#fff}
th,td{border:1px solid #ddd;padding:8px 12px;text-align:left}
th{background:#eef2ff}
tr:nth-child(even){background:#f8faff}
code{background:#eef;font-family:ui-monospace,Menlo,monospace;padding:1px 5px;border-radius:4px;font-size:.9em}
pre{background:#111827;color:#e5e7eb;padding:16px;border-radius:8px;overflow-x:auto}
pre code{background:none;color:inherit}
blockquote{border-left:4px solid #4f46e5;margin:1em 0;padding:4px 16px;background:#eef2ff}
a{color:#4f46e5}
footer{margin-top:3em;color:#666;font-size:.9em;border-top:1px solid #ddd;padding-top:1em}
"""


def inline(s: str) -> str:
    s = html.escape(s, quote=False)
    s = re.sub(r"!\[([^\]]*)\]\(([^)]+)\)", r'<img src="\2" alt="\1">', s)  # images first
    s = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', s)
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
    s = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", s)
    s = re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"<i>\1</i>", s)
    return s


def render(md: str) -> str:
    out: list[str] = []
    lines = md.splitlines()
    i = 0
    while i < len(lines):
        line = lines[i]
        if line.startswith("```"):
            block = []
            i += 1
            while i < len(lines) and not lines[i].startswith("```"):
                block.append(lines[i]); i += 1
            out.append("<pre><code>" + html.escape("\n".join(block)) + "</code></pre>")
        elif line.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                cells = [c.strip() for c in lines[i].strip("|").split("|")]
                if not all(re.fullmatch(r":?-+:?", c) for c in cells):
                    rows.append(cells)
                i += 1
            if rows:
                t = ["<table>", "<tr>" + "".join(f"<th>{inline(c)}</th>" for c in rows[0]) + "</tr>"]
                for r in rows[1:]:
                    t.append("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>")
                t.append("</table>")
                out.append("".join(t))
            continue
        elif line.startswith("###"):
            out.append(f"<h3>{inline(line.lstrip('# ').strip())}</h3>")
        elif line.startswith("##"):
            out.append(f"<h2>{inline(line.lstrip('# ').strip())}</h2>")
        elif line.startswith("#"):
            out.append(f"<h1>{inline(line.lstrip('# ').strip())}</h1>")
        elif line.startswith(">"):
            out.append(f"<blockquote>{inline(line.lstrip('> ').strip())}</blockquote>")
        elif re.match(r"^- ", line):
            out.append(f"<li>{inline(line[2:])}</li>")
        elif line.startswith("_") and line.endswith("_") and len(line) > 2:
            out.append(f"<p><i>{inline(line.strip('_'))}</i></p>")
        elif line.strip():
            out.append(f"<p>{inline(line)}</p>")
        i += 1
    return "\n".join(out)


def page(title: str, body: str, footer: str = "") -> str:
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(title)}</title><style>{CSS}</style></head><body>
{body}
<footer>{footer}</footer></body></html>"""


def sparkline(points: list[float], width: int = 120, height: int = 28) -> str:
    """Tiny inline SVG line chart; deterministic layout."""
    if len(points) < 2:
        return ""
    lo, hi = min(points), max(points)
    span = (hi - lo) or 1.0
    step = width / (len(points) - 1)
    coords = [(i * step, height - 2 - (v - lo) / span * (height - 6))
              for i, v in enumerate(points)]
    path = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in coords)
    return (f'<svg width="{width}" height="{height}" viewBox="0 0 {width} {height}"'
            f' xmlns="http://www.w3.org/2000/svg"><path d="{path}" fill="none"'
            f' stroke="#4f46e5" stroke-width="2"/></svg>')


def render_trends() -> str:
    """Trends page from results/history/<date>/<subject>.json snapshots."""
    import json
    history = Path("results/history")
    if not history.is_dir():
        return "<p>No history snapshots yet — the weekly workflow fills this in.</p>"
    dates = sorted(d.name for d in history.iterdir() if d.is_dir())
    by_subject: dict[str, dict[str, dict]] = {}
    for d in dates:
        for f in sorted((history / d).glob("*.json")):
            try:
                data = json.loads(f.read_text())
            except json.JSONDecodeError:
                continue
            by_subject.setdefault(data.get("subject", f.name), {})[d] = data
    out = ["<h2>Weekly trends</h2>"]
    for subject, snaps in sorted(by_subject.items()):
        weeks = sorted(snaps)
        p50 = [snaps[w].get("suites", {}).get("latency", {}).get("metrics", {}).get("search_p50_ms")
               for w in weeks]
        r5 = [snaps[w].get("suites", {}).get("recall", {}).get("metrics", {}).get("recall_at_5")
              for w in weeks]
        p50v = [v for v in p50 if isinstance(v, (int, float))]
        out.append(f"<h3>{html.escape(subject)}</h3><ul>"
                   f"<li>recall@5: {', '.join(str(v) for v in r5)}</li>"
                   f"<li>search p50 (ms): {', '.join(str(v) for v in p50)}</li></ul>")
        svg = sparkline(p50v)
        if svg:
            out.append(svg)
    return "\n".join(out)


def main() -> int:
    site = Path(sys.argv[1] if len(sys.argv) > 1 else "site")
    site.mkdir(parents=True, exist_ok=True)
    lb = Path("leaderboard.md")
    readme = Path("README.md")
    if lb.exists():
        (site / "leaderboard.html").write_text(
            page("membench-mcp — leaderboard", render(lb.read_text()) + render_trends(),
                 "Generated by membench report · <a href='https://github.com/lalithbuilds/membench-mcp'>github.com/lalithbuilds/membench-mcp</a>"))
    if readme.exists():
        body = render(readme.read_text())
        (site / "index.html").write_text(
            page("membench-mcp — the neutral MCP memory benchmark", body,
                 "© 2026 Lalith Alpuri · MIT · <a href='leaderboard.html'>live leaderboard</a>"))
    print(f"site built in {site}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
