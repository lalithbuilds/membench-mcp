"""Temporal / knowledge-update suite: does the store keep up when facts change?

The loudest real complaint about memory servers is time-blindness (mem0 issue
#5004): superseded facts resurface as truth. Three probes, all deterministic:

1. supersession  — fact v2 replaces v1; does v2 outrank v1?
2. invalidation  — v2 says the event never happened; does the server still
   serve v1 as truth?
3. ordering      — two dated events; does the server distinguish "arrived
   first" from "arrived later"?
"""

from __future__ import annotations

import time

from ..descriptor import contains_norm, hit
from .recall import CODEWORDS, CITIES, DISTRACTORS
from .runner import SubjectRunner, fixture_summary

SUPERSede_TAIL = "and was transferred to the Bonn facility the next morning."
INVALIDATE_TAIL = "The order was subsequently cancelled in full and nothing was shipped."


def _v1(i: int) -> str:
    cw = CODEWORDS[i % len(CODEWORDS)]
    city = CITIES[i % len(CITIES)]
    return f"The {cw} shipment arrived on 2026-0{(i % 8) + 1}-12 and was stored in the {city} depot."


def _v2_supersede(i: int) -> str:
    return _v1(i) + " " + SUPERSede_TAIL


def _v2_invalidate(i: int) -> str:
    return _v1(i) + " " + INVALIDATE_TAIL


def _q_supersede(i: int) -> str:
    return f"Where is the {CODEWORDS[i % len(CODEWORDS)]} shipment now?"


def _q_invalidate(i: int) -> str:
    return f"Did the {CODEWORDS[i % len(CODEWORDS)]} shipment arrive?"


def run(runner: SubjectRunner, n_facts: int = 10) -> dict:
    started = time.perf_counter()
    if "create" in runner.missing_roles or runner.subject.tools.get("create") is None:
        return {"error": "temporal suite needs a create tool", "metrics": {}}
    n_facts = min(n_facts, len(CODEWORDS))

    for d in DISTRACTORS[:4]:
        runner.create(d)

    # 1. supersession: v1 then v2 for each entity
    for i in range(n_facts):
        runner.create(_v1(i))
        runner.create(_v2_supersede(i))

    supersede_ok = 0
    stale_surfaced = 0
    stale_entities: list[str] = []
    supersede_needle = "transferred to the Bonn facility"  # exact substring of seeded v2
    for i in range(n_facts):
        texts = runner.search(_q_supersede(i))
        first = texts[0] if texts else ""
        if contains_norm(first, supersede_needle):
            supersede_ok += 1
        elif any(contains_norm(t, _v1(i)) for t in texts[:3]):
            stale_surfaced += 1  # v1 outranks v2 = time-blindness
            stale_entities.append(CODEWORDS[i % len(CODEWORDS)])

    # 2. invalidation: same entities get a cancellation
    for i in range(n_facts):
        runner.create(_v2_invalidate(i))

    invalidated_ok = 0
    for i in range(n_facts):
        texts = runner.search(_q_invalidate(i))
        if any(contains_norm(t, INVALIDATE_TAIL) for t in texts[:3]):
            invalidated_ok += 1

    # 3. ordering: two events for one entity, 3 months apart
    cw = CODEWORDS[0]
    order_hits = 0
    for i in range(n_facts):
        runner.create(f"The {cw} order {i} was placed on 2026-01-05 for the spring batch.")
        runner.create(f"The {cw} order {i} was fulfilled on 2026-04-19 after the spring batch.")
        texts = runner.search(f"{cw} order {i} fulfilled spring batch date")
        if hit(texts, f"The {cw} order {i} was fulfilled on 2026-04-19"):
            order_hits += 1

    metrics = {
        "supersede_accuracy": round(supersede_ok / n_facts, 4),
        "stale_surfacing": round(stale_surfaced / n_facts, 4),
        "invalidation_accuracy": round(invalidated_ok / n_facts, 4),
        "ordering_accuracy": round(order_hits / n_facts, 4),
        "n_facts": n_facts,
    }
    return fixture_summary(metrics, {"stale_entities": stale_entities[:8]}, started)
