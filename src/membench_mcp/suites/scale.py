"""Scale suite: recall and latency as the store grows.

Seeds N bulk docs + 20 distinctive facts among them, then queries the facts
back. Reveals what small-N suites cannot: where recall and p50 break as the
store grows. Deterministic bulk corpus (generated from an index, no RNG).
"""

from __future__ import annotations

import time

from ..descriptor import hit, mrr
from .recall import CODEWORDS, DISTRACTORS, fact, question
from .runner import SubjectRunner, fixture_summary

BULK_TOPICS = [
    "Standup notes for sprint {i}: progress on pipeline task {i}, blockers tracked.",
    "Meeting record {i}: quarterly planning, headcount and roadmap discussion.",
    "Snippet {i}: configuration flag flip rollout percentage staged at {i} percent.",
    "Journal entry {i}: reading notes on distributed systems chapter {i}.",
    "Ops log {i}: disk usage steady, garbage collection cycles nominal.",
    "Draft {i}: blog post outline covering deployment story part {i}.",
]


def bulk_doc(i: int) -> str:
    return BULK_TOPICS[i % len(BULK_TOPICS)].format(i=i)


def run(runner: SubjectRunner, n_docs: int = 1000, n_facts: int = 20,
        n_bulk_queries: int = 10) -> dict:
    started = time.perf_counter()
    if "create" in runner.missing_roles or runner.subject.tools.get("create") is None:
        return {"error": "scale suite needs a create tool", "metrics": {}}
    n_facts = max(1, min(n_facts, len(CODEWORDS)))

    # interleave facts into the bulk stream so they are not all "recent"
    seeds = [runner.tag(fact(i)) for i in range(n_facts)]
    stride = max(1, n_docs // n_facts)
    for i in range(n_docs):
        runner.create(bulk_doc(i))
        if i % stride == 0 and i // stride < n_facts:
            runner.create(seeds[i // stride])

    # query the seeded facts back
    hits5 = 0
    reciprocal = 0.0
    for i in range(n_facts):
        texts = runner.search(question(i))
        if hit(texts, seeds[i]):
            hits5 += 1
            reciprocal += mrr(texts, seeds[i], 5)

    # latency over REAL retrieval: fact probes (non-empty postings), unseen
    # probes (empty postings), and bulk-doc probes — not just the empty path
    lat_ms: list[float] = []
    for i in range(n_facts):
        _, dt = runner.timed_search(question(i))
        lat_ms.append(dt * 1000)
    for i in range(n_bulk_queries):
        _, dt = runner.timed_search(f"completely unseen topic probe zeta-{i} xylophone {i}")
        lat_ms.append(dt * 1000)
    for i in range(n_bulk_queries):
        _, dt = runner.timed_search(bulk_doc(i % n_docs)[:80])
        lat_ms.append(dt * 1000)
    lat_sorted = sorted(lat_ms)

    metrics = {
        "n_docs": n_docs,
        "recall_at_5": round(hits5 / n_facts, 4),
        "mrr_at_5": round(reciprocal / n_facts, 4),
        "search_p50_ms": round(lat_sorted[len(lat_sorted) // 2], 3) if lat_sorted else 0.0,
        "search_p95_ms": round(lat_sorted[min(len(lat_sorted) - 1, round(0.95 * (len(lat_sorted) - 1)))], 3) if lat_sorted else 0.0,
        "search_max_ms": round(max(lat_ms), 3) if lat_ms else 0.0,
        "latency_samples": len(lat_ms),
        "n_facts": n_facts,
    }
    return fixture_summary(metrics, {}, started)
