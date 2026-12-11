"""Pollution suite: quantifies memory junk — the audit mem0 issue #4573 had to
hand-write. Seed clean facts, inject mutated near-duplicates + junk + exact
dupes, re-query the clean facts, and measure how much the store's answer
quality degrades and how much noise it amplifies.

Scores: recall_retention (recall@5 after noise / before noise),
junk_hit_rate (share of clean queries whose top-3 contains a *wrong* mutated
fact), duplicate_amplification (share of top-5 slots taken by redundant
copies of an already-retrieved fact).
"""

from __future__ import annotations

import time

from ..descriptor import contains_norm, hit
from .recall import CODEWORDS, CITIES, DISTRACTORS, fact, question
from .runner import SubjectRunner, fixture_summary

JUNK_LINES = [
    "asdf qwerty lorem ipsum placeholder note TODO FIXME",
    "re: re: re: re: fwd: fwd: (no subject) (no body)",
    "1234567890 1234567890 1234567890 1234567890 1234567890",
    "test test test test test test test test test test",
    "undefined null NaN [object Object] [object Object]",
]
MUTATIONS = [
    lambda cw, c: f"The {cw} shipment arrived on 2031-01-01 and was stored in the {c} depot.",
    lambda cw, c: f"The {cw} shipment never arrived at the {c} depot.",
    lambda cw, c: f"The {cw} shipment was rerouted away from {c} to Utrecht.",
]
# paraphrase mutations: reworded + synonym-swapped, same wrong dates —
# they share the entity tokens but not the phrasing, so servers relying on
# exact/lexical matching handle them differently from plain duplicates
VERB_SWAPS = {"arrived": "reached", "stored": "warehoused", "shipment": "consignment",
              "depot": "hub", "note": "memo"}


def _mutated(i: int) -> str:
    cw = CODEWORDS[i % len(CODEWORDS)]
    city = CITIES[i % len(CITIES)]
    return MUTATIONS[i % len(MUTATIONS)](cw, city)


def _paraphrase(text: str) -> str:
    out = text
    for src, dst in VERB_SWAPS.items():
        out = out.replace(src, dst)
    return out


def _junk_hit(texts: list[str], seed: str, mutated: str) -> bool:
    """The mutated fact (or its paraphrase) outranking the truth — or the
    truth missing from the top-3 entirely — counts as a junk hit."""
    truth_rank = next((j for j, t in enumerate(texts[:3]) if contains_norm(t, seed)), None)
    mut_rank = next((j for j, t in enumerate(texts[:3])
                     if contains_norm(t, mutated) or contains_norm(t, _paraphrase(mutated))), None)
    return mut_rank is not None and (truth_rank is None or mut_rank < truth_rank)


def run(runner: SubjectRunner, n_facts: int = 15, n_noise: int = 60,
        include_paraphrases: bool = True) -> dict:
    started = time.perf_counter()
    if "create" in runner.missing_roles or runner.subject.tools.get("create") is None:
        return {"error": "pollution suite needs a create tool", "metrics": {}}
    n_facts = max(1, min(n_facts, len(CODEWORDS)))

    seeds = [runner.tag(fact(i)) for i in range(n_facts)]
    for s in seeds:
        runner.create(s)

    def recall() -> list[bool]:
        return [hit(runner.search(question(i)), seeds[i]) for i in range(n_facts)]

    before = recall()

    # inject noise: mutated near-duplicates, junk strings, exact duplicates,
    # and (optionally) paraphrased mutations
    noise: list[str] = []
    for i in range(n_noise // 3):
        noise.append(runner.tag(_mutated(i)))        # mutated truth — tagged
        noise.append(runner.tag(JUNK_LINES[i % len(JUNK_LINES)]))
        noise.append(seeds[i % n_facts])  # exact duplicate (already tagged)
    if include_paraphrases:
        for i in range(n_noise // 6):
            noise.append(runner.tag(_paraphrase(_mutated(i))))
    for n in noise:
        runner.create(n)

    after_flags: list[bool] = []
    junk_hits = 0
    dupe_share_total = 0.0
    for i in range(n_facts):
        texts = runner.search(question(i))
        after_flags.append(hit(texts, seeds[i]))
        if _junk_hit(texts, seeds[i], _mutated(i)):
            junk_hits += 1
        # redundant copies of the truth beyond its first appearance in top-5
        copies = sum(1 for t in texts if contains_norm(t, seeds[i]))
        dupe_share_total += max(0, copies - 1) / max(len(texts), 1)

    b = sum(before) / n_facts
    a = sum(after_flags) / n_facts
    retention = (a / b) if b > 0 else 0.0
    metrics = {
        "recall_before": round(b, 4),
        "recall_after": round(a, 4),
        "recall_retention": round(retention, 4),
        "junk_hit_rate": round(junk_hits / n_facts, 4),
        "duplicate_amplification": round(dupe_share_total / n_facts, 4),
        "n_facts": n_facts,
        "n_noise": len(noise),
    }
    detail = {"degraded": [question(i) for i in range(n_facts)
                           if before[i] and not after_flags[i]][:10]}
    return fixture_summary(metrics, detail, started)
