"""Recall suite: seed distinctive facts among distractors, then query them back.

Deterministic corpus (fixed seed lists, no RNG) so scores are comparable
across servers and runs. Scores: recall@1, recall@5, MRR@5.
"""

from __future__ import annotations

import time

from ..descriptor import hit, mrr
from .runner import SubjectRunner, fixture_summary

CODEWORDS = [
    "amber-heron", "copper-fox", "dusted-lynx", "ember-owl", "fable-crane",
    "garnet-moth", "hollow-ibis", "ivory-wolf", "juniper-elk", "kelp-raven",
    "lunar-mink", "marble-finch", "nova-hare", "onyx-stork", "pearl-lynx",
    "quartz-wren", "ripple-moose", "slate-heron", "topaz-colt", "umber-tern",
    "velvet-puma", "willow-crab", "xenon-gull", "yarrow-dove", "zinc-otter",
    "basalt-ermine", "cedar-shrike", "dune-pike", "echo-marten", "flint-coot",
]
CITIES = ["Udaipur", "Innsbruck", "Valparaíso", "Rennes", "Kanazawa", "Tbilisi",
          "Curitiba", "Aarhus", "Ljubljana", "Nashik"]
DISTRACTORS = [
    "Architecture review: the ingest pipeline should batch writes and flush on interval.",
    "Team offsite notes: focus next quarter on onboarding latency and docs coverage.",
    "Vendor quote received; storage price per GB drops at the annual tier boundary.",
    "Design decision: retry storm protection uses a token bucket at the edge.",
    "Security audit follow-up: rotate staging credentials and close unused ports.",
    "Benchmark methodology note: cold-start runs are excluded from steady-state medians.",
]


def fact(i: int) -> str:
    cw = CODEWORDS[i % len(CODEWORDS)]
    city = CITIES[i % len(CITIES)]
    day = (i % 27) + 1
    return f"The {cw} shipment arrived on 2026-{(i % 12) + 1:02d}-{day:02d} and was stored in the {city} depot."


def question(i: int) -> str:
    return f"When did the {CODEWORDS[i % len(CODEWORDS)]} shipment arrive?"


def run(runner: SubjectRunner, n_facts: int = 20, n_distractors: int = 10) -> dict:
    started = time.perf_counter()
    n_facts = max(1, min(n_facts, len(CODEWORDS)))
    if "create" in runner.missing_roles or runner.subject.tools.get("create") is None:
        return {"error": "recall suite needs a create tool", "metrics": {}}

    seeds = [runner.tag(fact(i)) for i in range(n_facts)]
    distract = [DISTRACTORS[i % len(DISTRACTORS)] for i in range(n_distractors)]
    interleaved: list[str] = []
    for i in range(max(n_facts, n_distractors)):
        if i < n_facts:
            interleaved.append(seeds[i])
        if i < n_distractors:
            interleaved.append(distract[i])
    for doc in interleaved:
        runner.create(doc)

    hits1 = hits5 = 0.0
    reciprocal = 0.0
    misses: list[dict] = []
    for i in range(n_facts):
        texts = runner.search(question(i))
        needle = seeds[i]
        if hit(texts, needle):
            hits5 += 1
            if hit(texts[:1], needle):
                hits1 += 1
            reciprocal += mrr(texts, needle, 5)
        elif len(misses) < 5:
            misses.append({"query": question(i), "expected": needle,
                           "got": texts[:3]})

    metrics = {
        "recall_at_1": round(hits1 / n_facts, 4),
        "recall_at_5": round(hits5 / n_facts, 4),
        "mrr_at_5": round(reciprocal / n_facts, 4),
        "n_facts": n_facts,
        "n_distractors": n_distractors,
    }
    return fixture_summary(metrics, {"misses": misses}, started)
