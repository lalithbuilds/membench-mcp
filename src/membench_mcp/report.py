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


def render(results: list[dict], include_unverified: bool = True) -> str:
    lines = [
        "# membench-mcp leaderboard",
        "",
        "All numbers produced by `membench run` in CI against real server processes.",
        "A checkmark means the run is reproducible from the committed descriptor + CI log.",
        "",
        f"_Last updated: {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}_",
        "",
    ]
    for suite, cols in METRIC_COLS.items():
        rows = [r for r in results if suite in r.get("suites", {})
                and r["suites"][suite].get("metrics")]
        if not rows:
            continue
        asc = metric_is_lower_better(suite, cols[0])

        def key(r):
            v = r["suites"][suite]["metrics"].get(cols[0], 0)
            return v if isinstance(v, (int, float)) else 0

        rows.sort(key=key, reverse=not asc)
        lines += [f"## {suite}", "",
                  "| subject | " + " | ".join(cols) + " | verified |",
                  "|---|" + "---|" * (len(cols) + 1)]
        for r in rows:
            m = r["suites"][suite]["metrics"]
            vals = " | ".join(_fmt(m.get(c, "-")) for c in cols)
            mark = "yes" if r.get("verified") else "pending"
            if not include_unverified and not r.get("verified"):
                continue
            lines.append(f"| [{r['subject']}](subjects/{r['subject']}.json) | {vals} | {mark} |")
        lines.append("")

    if not lines[-1]:
        lines.pop()
    return "\n".join(lines) + "\n"
