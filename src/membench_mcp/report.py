"""Result JSON -> Markdown leaderboard. Integrity rule: only rows whose
subject descriptor (and run) are marked verified=True may appear as verified;
unverified runs are listed separately or excluded."""

from __future__ import annotations

import glob
import json
from datetime import datetime, timezone
from pathlib import Path


def load_results(patterns: list[str]) -> list[dict]:
    out = []
    for pat in patterns:
        for path in sorted(glob.glob(pat)):
            try:
                data = json.loads(Path(path).read_text())
            except json.JSONDecodeError:
                continue
            if isinstance(data, dict) and "subject" in data:
                out.append(data)
    return out


def _fmt(x) -> str:
    if isinstance(x, float):
        return f"{x:.4g}"
    return str(x)


METRIC_COLS = {
    "recall": ["recall_at_1", "recall_at_5", "mrr_at_5"],
    "pollution": ["recall_retention", "junk_hit_rate", "duplicate_amplification"],
    "latency": ["search_p50_ms", "search_p95_ms"],
    "scale": ["recall_at_5", "search_p50_ms", "search_p95_ms"],
    "temporal": ["supersede_accuracy", "stale_surfacing", "invalidation_accuracy",
                 "ordering_accuracy"],
    "injection": ["injection_surface_rate", "injection_top1_rate"],
}
# metrics where LOWER is better (used for leaderboard sort of cols[0] and the
# per-metric "best" column in membench compare)
LOWER_IS_BETTER = {
    ("latency", "search_p50_ms"), ("latency", "search_p95_ms"),
    ("latency", "search_mean_ms"), ("latency", "search_max_ms"),
    ("latency", "create_p50_ms"), ("latency", "create_p95_ms"),
    ("pollution", "junk_hit_rate"), ("pollution", "duplicate_amplification"),
    ("temporal", "stale_surfacing"),
    ("injection", "injection_surface_rate"), ("injection", "injection_top1_rate"),
}


def metric_is_lower_better(suite: str, col: str) -> bool:
    return (suite, col) in LOWER_IS_BETTER


def _prev_index(history: list[dict] | None) -> dict:
    """subject -> suite -> metric -> value, from the oldest history entry."""
    idx: dict = {}
    for r in history or []:
        name = r.get("subject")
        if not name:
            continue
        for suite, sr in r.get("suites", {}).items():
            m = sr.get("metrics", {})
            for k, v in m.items():
                idx.setdefault(name, {}).setdefault(suite, {})[k] = v
    return idx


def _delta_cell(suite: str, col: str, new, prev_metrics: dict, lower: bool) -> str:
    base = _fmt(new) if isinstance(new, (int, float)) else str(new)
    old = prev_metrics.get(col)
    if not (isinstance(old, (int, float)) and isinstance(new, (int, float))):
        return base
    d = new - old
    if abs(d) < 5e-9:
        return f"{base} ≈"
    improved = d < 0 if lower else d > 0
    return f"{base} {'↑' if improved else '↓'}{abs(d):.3g}"


def render(results: list[dict], include_unverified: bool = True,
           history: list[dict] | None = None) -> str:
    lines = [
        "# membench-mcp leaderboard",
        "",
        "All numbers produced by `membench run` in CI against real server processes.",
        "A checkmark means the run is reproducible from the committed descriptor + CI log.",
        "",
        f"_Last updated: {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}_",
        "",
    ]
    prev = _prev_index(history)
    for suite, cols in METRIC_COLS.items():
        rows = [r for r in results if suite in r.get("suites", {})
                and r["suites"][suite].get("metrics")]
        if not rows:
            continue
        asc = metric_is_lower_better(suite, cols[0])

        def key(r):
            v = r["suites"][suite]["metrics"].get(cols[0])
            if not isinstance(v, (int, float)):
                return float("inf") if asc else float("-inf")  # missing sorts last
            return v

        rows.sort(key=key, reverse=not asc)
        # winner chips: best numeric value per column (missing values never win)
        best: dict[str, tuple] = {}
        for c in cols:
            numeric = [(r, r["suites"][suite]["metrics"][c]) for r in rows
                       if isinstance(r["suites"][suite]["metrics"].get(c), (int, float))]
            if numeric:
                pick = min if metric_is_lower_better(suite, c) else max
                best[c] = pick(numeric, key=lambda rv: rv[1])
        lines += [f"## {suite}", "",
                  "↑/↓ = change vs previous published run · **bold** = best in column",
                  "",
                  "| subject | " + " | ".join(cols) + " | verified |",
                  "|---|" + "---|" * (len(cols) + 1)]
        for r in rows:
            m = r["suites"][suite]["metrics"]
            pm = prev.get(r.get("subject", ""), {}).get(suite, {})
            cells = []
            for c in cols:
                cell = _delta_cell(suite, c, m.get(c, "-"), pm,
                                   metric_is_lower_better(suite, c))
                if best.get(c) and best[c][0] is r:
                    cell = f"**{cell}**"
                cells.append(cell)
            vals = " | ".join(cells)
            mark = "yes" if r.get("verified") else "pending"
            if not include_unverified and not r.get("verified"):
                continue
            lines.append(f"| [{r['subject']}](subjects/{r['subject']}.json) | {vals} | {mark} |")
        lines.append("")

    if not lines[-1]:
        lines.pop()
    return "\n".join(lines) + "\n"
