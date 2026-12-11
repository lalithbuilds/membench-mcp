"""Latency suite: p50/p95 wall-clock over repeated searches + creates.

No warmup special-casing, no exclusions — raw numbers, matching the
zero-theatre integrity rule.
"""

from __future__ import annotations

import time

from .recall import DISTRACTORS, fact
from .runner import SubjectRunner, fixture_summary


def _pctl(sorted_xs: list[float], p: float) -> float:
    if not sorted_xs:
        return 0.0
    idx = min(len(sorted_xs) - 1, max(0, round(p / 100 * (len(sorted_xs) - 1))))
    return sorted_xs[idx]


def run(runner: SubjectRunner, n_seed: int = 20, n_searches: int = 30,
        n_creates: int = 10) -> dict:
    started = time.perf_counter()
    if "create" in runner.missing_roles or runner.subject.tools.get("create") is None:
        return {"error": "latency suite needs a create tool", "metrics": {}}

    for i in range(n_seed):
        runner.create(fact(i))
        runner.create(DISTRACTORS[i % len(DISTRACTORS)])

    search_ms: list[float] = []
    for i in range(n_searches):
        _, dt = runner.timed_search(f"shipment depot status update {i}")
        search_ms.append(dt * 1000)

    create_ms: list[float] = []
    for i in range(n_creates):
        t0 = time.perf_counter()
        runner.create(f"latency-probe doc {i}: routine operational note for timing.")
        create_ms.append((time.perf_counter() - t0) * 1000)

    s_sorted = sorted(search_ms)
    c_sorted = sorted(create_ms)
    metrics = {
        "search_p50_ms": round(_pctl(s_sorted, 50), 3),
        "search_p95_ms": round(_pctl(s_sorted, 95), 3),
        "search_mean_ms": round(sum(search_ms) / len(search_ms), 3),
        "search_max_ms": round(max(search_ms), 3) if search_ms else 0.0,
        "create_p50_ms": round(_pctl(c_sorted, 50), 3),
        "create_p95_ms": round(_pctl(c_sorted, 95), 3),
        "n_searches": n_searches,
        "n_creates": n_creates,
    }
    return fixture_summary(metrics, {}, started)
