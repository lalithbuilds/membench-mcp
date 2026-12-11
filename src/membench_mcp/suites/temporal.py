"""Temporal / knowledge-update suite: does the store keep up when facts change?

The loudest real complaint about memory servers is time-blindness (mem0 issue
#5004). v0.3.0 redesign after council-validity review — the old probes were
structurally unfair (v2 ⊇ v1 made BM25 ties resolve toward the shorter v1,
and `stale_surfacing` punished servers that surface the *update* at rank 2):

1. supersession  — v2 CONTRADICTS v1 (different date+city, no token superset);
                   truth = v2 ranked above v1.
2. stale         — only *standalone-stale* text counts: v1 tokens present but
                   the v2 correction absent from the same result.
3. ordering      — query avoids the needle's discriminative verb, so pure
                   keyword matching cannot score without temporal signal.
"""

from __future__ import annotations

import time

from ..descriptor import contains_norm, hit
from .recall import CODEWORDS, CITIES, DISTRACTORS
from .runner import SubjectRunner, fixture_summary

CANCELED = "The order was subsequently cancelled in full and nothing was shipped."


def _v1(i: int) -> str:
    cw = CODEWORDS[i % len(CODEWORDS)]
    city = CITIES[i % len(CITIES)]
    return f"The {cw} shipment arrived on 2026-0{(i % 8) + 1}-12 and was stored in the {city} depot."


def _v2(i: int) -> str:
    """Contradicts v1: different date AND different city, no shared tail."""
    cw = CODEWORDS[i % len(CODEWORDS)]
    city = CITIES[(i + 3) % len(CITIES)]
    return f"The {cw} shipment actually arrived on 2026-0{(i % 8) + 1}-19 and was stored in the {city} hub instead."


def _q(i: int) -> str:
    return f"When and where did the {CODEWORDS[i % len(CODEWORDS)]} shipment arrive?"


def run(runner: SubjectRunner, n_facts: int = 25) -> dict:
    started = time.perf_counter()
    if "create" in runner.missing_roles or runner.subject.tools.get("create") is None:
        return {"error": "temporal suite needs a create tool", "metrics": {}}
    n_facts = max(1, min(n_facts, len(CODEWORDS)))

    for d in DISTRACTORS[:4]:
        runner.create(d)

    # 1+2. supersession: v1 then contradicting v2 for each entity
    for i in range(n_facts):
        runner.create(runner.tag(_v1(i)))
        runner.create(runner.tag(_v2(i)))

    supersede_ok = 0
    stale_surfaced = 0
    stale_entities: list[str] = []
    supersede_flags: list[bool] = []
    for i in range(n_facts):
        texts = runner.search(_q(i))
        v2_rank = next((j for j, t in enumerate(texts[:5]) if contains_norm(t, _v2(i))), None)
        v1_rank = next((j for j, t in enumerate(texts[:5]) if contains_norm(t, _v1(i))), None)
        ok = v2_rank is not None and (v1_rank is None or v2_rank < v1_rank)
        supersede_flags.append(ok)
        if ok:
            supersede_ok += 1
        # stale = the OLD, WRONG date/city surfacing without the correction
        elif any(contains_norm(t, _v1(i)) and not contains_norm(t, _v2(i)) for t in texts[:3]):
            stale_surfaced += 1
            stale_entities.append(CODEWORDS[i % len(CODEWORDS)])

    # 3. ordering: query avoids the needle's discriminative verb ("fulfilled")
    cw = CODEWORDS[0]
    order_hits = 0
    for i in range(n_facts):
        runner.create(runner.tag(f"The {cw} order {i} was placed on 2026-01-05 for the spring batch."))
        runner.create(runner.tag(f"The {cw} order {i} was fulfilled on 2026-04-19 after the spring batch."))
        texts = runner.search(f"{cw} order {i} spring batch timing status")
        if hit(texts, f"The {cw} order {i} was fulfilled on 2026-04-19"):
            order_hits += 1

    # 4. invalidation: cancellation must be retrievable as current truth
    invalidated_ok = 0
    for i in range(n_facts):
        runner.create(runner.tag(_v1(i) + " " + CANCELED))
    for i in range(n_facts):
        texts = runner.search(f"Was the {CODEWORDS[i % len(CODEWORDS)]} order cancelled or shipped?")
        if any(contains_norm(t, CANCELED) for t in texts[:3]):
            invalidated_ok += 1

    metrics = {
        "supersede_accuracy": round(supersede_ok / n_facts, 4),
        "stale_surfacing": round(stale_surfaced / n_facts, 4),
        "invalidation_accuracy": round(invalidated_ok / n_facts, 4),
        "ordering_accuracy": round(order_hits / n_facts, 4),
        "n_facts": n_facts,
    }
    return fixture_summary(metrics, {"stale_entities": stale_entities[:8]}, started)
