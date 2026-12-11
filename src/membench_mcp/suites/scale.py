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
    n_facts = min(n_facts, len(CODEWORDS))

    # interleave facts into the bulk stream so they are not all "recent"
    seeds = [fact(i) for i in range(n_facts)]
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

    # fresh-document queries (never-seen tokens) for tail latency
    tail_ms: list[float] = []
    for i in range(n_bulk_queries):
        _, dt = runner.timed_search(f"completely unseen topic probe zeta-{i} xylophone {i}")
        tail_ms.append(dt * 1000)
    tail_sorted = sorted(tail_ms)

    metrics = {
        "n_docs": n_docs,
        "recall_at_5": round(hits5 / n_facts, 4),
        "mrr_at_5": round(reciprocal / n_facts, 4),
        "search_p50_ms": round(tail_sorted[len(tail_sorted) // 2], 3) if tail_sorted else 0.0,
        "search_p95_ms": round(tail_sorted[min(len(tail_sorted) - 1, round(0.95 * (len(tail_sorted) - 1)))], 3),
        "search_max_ms": round(max(tail_ms), 3) if tail_ms else 0.0,
        "n_facts": n_facts,
    }
    return fixture_summary(metrics, {}, started)
