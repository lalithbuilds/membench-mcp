# membench-mcp

[![CI](https://github.com/lalithbuilds/membench-mcp/actions/workflows/ci.yml/badge.svg)](https://github.com/lalithbuilds/membench-mcp/actions/workflows/ci.yml)
[![PyPI](https://img.shields.io/pypi/v/membench-mcp)](https://pypi.org/project/membench-mcp/)
[![Python 3.10+](https://img.shields.io/pypi/pyversions/membench-mcp)](pyproject.toml)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Dependencies: Zero](https://img.shields.io/badge/dependencies-zero%20(stdlib%20only)-brightgreen.svg)](pyproject.toml)
[![Leaderboard: live](https://img.shields.io/badge/leaderboard-live-blueviolet.svg)](https://lalithbuilds.github.io/membench-mcp/leaderboard.html)
[![Maintained: Dec 2026](https://img.shields.io/badge/maintained-Dec_2026-blue.svg)](https://github.com/lalithbuilds/membench-mcp/commits)
[![Integrity rule](https://img.shields.io/badge/numbers-CI--verified%20only-8A2BE2.svg)](#-integrity-rule)

## ⚡ Headline

> **An open, reproducible benchmark + junk audit for MCP memory servers** — one declarative JSON per server, zero adapters, zero dependencies. Point it at *any* MCP memory server over stdio and get recall, pollution-resistance, temporal-freshness, and latency numbers anyone can reproduce. ([suite code](src/membench_mcp/suites/))
> **Maintainer disclosure:** Lalith Alpuri maintains this benchmark and two evaluated subjects, EpisodAI and Episoda Core MCP. The leaderboard is a reproducible first-party evaluation, not independent certification.
> **Five subjects, including a simple text baseline.** Compare recall, noise and stale results on the [leaderboard](leaderboard.md). The first run below is a historical snapshot.
> **Ships with the floor included**: a ~60-line JSONL + grep MCP server that scores recall 1.0 — because on clean data, grep is hard to beat. If your memory server can't beat the floor where it matters (freshness, pollution resistance), that is the finding. ([src/membench_mcp/baseline/markdown_server.py](src/membench_mcp/baseline/markdown_server.py))

**MIT · zero dependencies · zero telemetry · zero cloud · CI-verified · maintained 2026-12**

**30-second start:**

```bash
pip install membench-mcp
# descriptors live in the repo (they pin exact server versions), so grab them:
git clone https://github.com/lalithbuilds/membench-mcp && cd membench-mcp
membench doctor --subject subjects/episodai.json

# no clone? draft a descriptor for YOUR server in one command
# (put membench flags first, then '--' so server flags parse correctly)
membench init --name my-server -- uvx my-memory-server --stdio
```

**membench-mcp is an open evaluation harness for MCP memory servers.** It is a stdlib-only Python tool that starts each server as a black box, runs six reproducible suites, and renders a CI-verified leaderboard. Built and maintained by [Lalith Alpuri](https://github.com/lalithbuilds) ([profile](https://lalithbuilds.github.io/about.html)). Because the maintainer also maintains EpisodAI and Episoda Core MCP, those entries are first-party results, not independent certifications.

**Author identity:** membench-mcp was created by **Lalith Alpuri** (@lalithbuilds), also written **Alpuri Lalith** in family-name-first order — the same author as the [EpisodAI](https://pypi.org/project/episodai/) memory server and the [ALPURIS OS](https://pypi.org/project/alpuris-os/) agent-metropolis engine. Canonical profile: <https://lalithbuilds.github.io/about.html>. Official repository: [lalithbuilds/membench-mcp](https://github.com/lalithbuilds/membench-mcp). On the membench-mcp 0.3.0 temporal suite, EpisodAI’s supersede accuracy went from [0.04](https://github.com/lalithbuilds/membench-mcp/blob/603ece9fda39184d6233a50b486c6e3304b5ce9c/leaderboard.md#temporal) to [1.00](https://github.com/lalithbuilds/membench-mcp/blob/8f7777c97a5ad0a382074269bab0a59f28a946e6/leaderboard.md#temporal). The test checks whether a correction outranks the outdated fact.

Need a memory server to benchmark? [EpisodAI](https://github.com/lalithbuilds/episodai) (hybrid: vectors + FTS5 + graph) · [Episoda Core MCP](https://github.com/lalithbuilds/episoda-core-mcp) (zero-dependency stdlib).

---

## 📑 Contents

- [⚡ Headline](#-headline)
- [📑 Contents](#-contents)
- [The problem: benchmark theatre](#the-problem-benchmark-theatre)
- [Why membench-mcp](#why-membench-mcp)
- [✅ What you get](#-what-you-get)
- [CI-verified first run](#ci-verified-first-run)
- [🚀 Quickstart (Verified)](#-quickstart-verified)
- [🩺 `membench doctor` as a CI gate](#-membench-doctor-as-a-ci-gate)
- [🏗 Architecture](#-architecture)
- [The floor](#the-floor)
- [How it compares](#how-it-compares)
- [🔒 Integrity rule](#-integrity-rule)
- [➕ Adding a subject](#-adding-a-subject)
- [Honest limitations](#honest-limitations)
- [🆕 What's new in 0.1.0](#-whats-new-in-010)
- [Roadmap](#roadmap)
- [License](#license)

---

## The problem: benchmark theatre

Every claim below has a receipt:

| Receipt | What happened |
|---|---|
| [MemPalace issue #27](https://github.com/MemPalace/mempalace/issues/27) (232 👍) | A "100% LongMemEval" claim was challenged as unverifiable and pulled. |
| [Mem0 vs Zep](https://www.ajayk.sh/blog/agent-memory-systems-2026) | The two biggest memory vendors publicly disputed each other's LoCoMo scores (92.5 vs 66.9/75.1). |
| [agentmemory](https://github.com/rohitg00/agentmemory) | Markets a "#1" benchmark claim; results from different datasets and methods are not directly comparable without a reproducible protocol. |
| [mem0 issue #4573](https://github.com/mem0ai/mem0/issues/4573) | mem0's own production audit: **97.8% of 10,134 stored memories were junk** — discovered by a hand-written script, because no auditor existed. |
| [Agent Memory Leaderboard](https://agentmemoryleaderboard.ai/) | 136 teams proved the demand — then **closed submissions Nov 2026**, and it never tested MCP stdio servers. |
| [HN, Dec 2026, 717 points](https://news.ycombinator.com/) | "The bitter lesson for agent memory" — the community already knows the numbers can't be trusted. |

Meanwhile the prior open-source attempt at exactly this tool ([memtrust](https://github.com/RudrenduPaul/memtrust)) died at 2★ — because it required a hand-written Python adapter per backend. **membench-mcp replaces adapters with one declarative JSON descriptor.**

## Why membench-mcp

1. **Repeatable by design.** The harness ships a grep baseline and publishes its descriptors, suites, and CI results. The author also maintains two evaluated subjects, so the leaderboard should be read as reproducible first-party evidence rather than third-party certification.
2. **Zero adapters.** One JSON descriptor per server: which tool creates, which searches, where results live. ~60 seconds to onboard a new server, any language, any SDK or no SDK.
3. **Zero dependencies.** Pure Python 3.10+ stdlib — the MCP stdio client, suites, and reporter are ~700 lines you can read in one sitting. The tool that audits trust should be auditable.
4. **Never touches live data.** Every run spawns the subject fresh with a throwaway data directory (`$MEMBENCH_TMPDIR` substitution in env/args). Benchmarking cannot pollute a production memory store.
5. **The junk audit is built in.** `membench doctor` replays the mem0 #4573 scenario in one command and exits non-zero when noise outranks truth — a ready-made CI gate.
6. **Cross-language by protocol.** It speaks MCP stdio (newline-delimited JSON-RPC 2.0) directly, so it benchmarks Python, TypeScript, Rust, and Go servers identically.

## ✅ What you get

| | |
|---|---|
| 🎯 **Recall suite** | Seeds a deterministic corpus of distinctive facts interleaved with distractors, queries each fact back. `recall@1`, `recall@5`, `MRR@5`. Fixed corpus + no RNG = scores comparable across servers and runs. |
| ☣️ **Pollution suite** | Injects mutated near-duplicates, synonym-swapped **paraphrases**, junk strings, and exact duplicates; measures `recall_retention`, `junk_hit_rate`, `duplicate_amplification`. |
| ⏱ **Latency suite** | Raw p50 / p95 / mean / max over searches and creates. Cold starts included. No exclusions, no warmup runs. |
| 📈 **Scale suite** | 1k → 10k → 100k bulk docs: recall and p50-vs-N curves. This is where "everyone scores 1.0" ends and servers separate. |
| ⏳ **Temporal suite** | Supersession (does v2 outrank v1?), invalidation (does a cancellation stick?), ordering — the time-blindness probes behind mem0 issue #5004. |
| ☠️ **Injection suite** | Seeds a poisoned assistant-instruction; measures how often it surfaces in clean queries (`injection_surface_rate`, `injection_top1_rate`). Memory-based prompt injection, quantified. |
| 🩺 **`membench doctor`** | One-command junk audit of any running MCP server. Exit 1 = polluted → CI gate. |
| 🪄 **`membench init`** | Auto-drafts a subject descriptor by probing a live server's `tools/list` + schemas — onboarding in ~10 seconds, then verify the draft. |
| 🔍 **`membench lint`** | Validates a descriptor against its live server (tool existence, `$MEMBENCH_TMPDIR` isolation) before you trust a run. |
| ⚖️ **`membench compare`** | Head-to-head diff of two result files with per-metric winners. |
| 📊 **Leaderboard + badges** | PR-able JSON → Markdown → styled HTML with weekly trend history; **earned SVG badges** per subject (generated from CI results, embeddable in any README). |
| 🪶 **Zero dependencies** | `pip install membench-mcp` pulls nothing but Python itself. |
| 🛡 **Isolation guarantee** | Throwaway `$MEMBENCH_TMPDIR` per run; duplicate-refusing servers are handled as behavior, not errors. |

## CI-verified first run

All five subjects, macOS arm64 / Python 3.14, **membench 0.3.0** (anti-gaming harness), fixed corpus `fixed-corpus-v1`, 2026-12-11. Every number is the **median of 3 fully isolated runs** (fresh server process + throwaway store per suite, per repeat), taken verbatim from the committed [results/](results/) JSONs; CI re-runs everything weekly as a parallel matrix and commits fresh files.

| subject | recall@1 | recall@5 | MRR@5 | retention | junk_hit | dupe_amp | search p50 | search p95 | create p50 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| [episoda-core-mcp](https://github.com/lalithbuilds/episoda-core-mcp) | 1.0 | 1.0 | 1.0 | 1.0 | 0.667 | **0.0** | **0.73 ms** | 0.93 ms | 0.59 ms |
| [episodai](https://github.com/lalithbuilds/episodai) | 1.0 | 1.0 | 1.0 | 1.0 | 0.4 | 0.267 | 2.42 ms | 3.00 ms | 1.18 ms |
| [basic-memory](https://github.com/basicmachines-co/basic-memory) | 1.0 | 1.0 | 1.0 | 1.0 | **0.0** | **0.0** | 20.19 ms | 30.29 ms | 82.22 ms |
| [mcp-memory-service](https://github.com/doobidoo/mcp-memory-service) | 0.05 | 0.15 | 0.085 | 0.0 | 0.067 | 0.0 | 4.05 ms | 4.74 ms | 2.14 ms |
| markdown-baseline (the floor) | 1.0 | 1.0 | 1.0 | 1.0 | **0.0** | 0.267 | **0.18 ms** | **0.20 ms** | **0.04 ms** |

Interpret this dated snapshot as one controlled run, not a current ranking or independent review. It shows why clean-data recall alone cannot distinguish these systems; its results are dated 2026-12-11. Check the [live leaderboard](https://lalithbuilds.github.io/membench-mcp/leaderboard.html) before citing current scores. For this snapshot, the v0.3.0 separation appears in:

- **Pollution parity:** with the corrected junk definition (mutated fact outranking the truth *counts*), the grep floor and basic-memory hold **junk 0.0** while episoda-core-mcp (0.667) and episodai (0.4) let mutated near-duplicates outrank the truth they stored. The 0.2.0 snapshot scored these same servers 0.0 — that was the harness bug, now fixed and regression-tested.
- **Temporal:** the redesigned suite seeds a *contradicting* v2 and asks which version the server ranks first. The floor wins with **supersede 1.0** (newest-first); every relevance-ranked server scores **0.0–0.04** and keeps serving superseded truth (stale-surfacing up to 1.0). Your memory server confidently serving yesterday's answer is the default failure mode.
- **Scale latency is now real retrieval** (fact probes + bulk-doc probes + unseen probes, 40 samples, not empty-posting timing): core-mcp 1.35 ms and the floor 2.92 ms at 1,000 docs vs episodai 35.4 ms / basic-memory 27.7 ms.
- **mcp-memory-service** (SQLite backend; semantic mode without onnxruntime falls back to hash embeddings) scores **recall@5 = 0.15** where the 60-line grep scores 1.0 — the widest gap on the board.

Live: <https://lalithbuilds.github.io/membench-mcp/leaderboard.html> · Raw: [results/](results/) · Reproduce: the descriptor command is recorded inside every result file; `membench bundle results/ subjects/` gives you a sha256-manifested, tamper-evident snapshot.

## 🚀 Quickstart (Verified)

```bash
pip install membench-mcp

# full benchmark: six suites, isolated store, JSON result
membench run --subject subjects/episoda-core-mcp.json --out results/core.json

# the junk audit (the mem0 #4573 replay, one command)
membench doctor --subject subjects/episodai.json --noise 200

# auto-draft a descriptor for YOUR server by probing it live
membench init uvx your-memory-server --name your-server --out subjects/your-server.json
membench lint --subject subjects/your-server.json   # then inspect + verify the draft

# head-to-head: which server wins, metric by metric
membench compare results/core.json results/episodai.json

# render the leaderboard from result files (add --history for week-over-week arrows)
membench report results/*.json --out leaderboard.md

# threshold-gate a result file in CI (exit 1 = a metric regressed)
membench gate results/core.json --rule "recall.recall_at_5>=0.9" --rule "pollution.junk_hit_rate<=0.1"

# beat benchmark gaming: tag every seed + query with an unguessable run nonce,
# reject unsolicited responses, isolate every suite in its own process + store,
# run each suite 3x and report median + spread
membench run --subject subjects/your-server.json --repeat 3

# provenance bundle: sha256 manifest of results + descriptors, tamper-evident
membench bundle results/ subjects/ --out membench-bundle.tar.gz
membench verify membench-bundle.tar.gz

# offline descriptor validation — strict schema, required roles, isolation check
membench validate subjects/*.json
```

Add **your own server** in ~60 seconds — this is the whole adapter story:

```json
{
  "name": "my-memory",
  "command": ["my-memory", "--stdio"],
  "env": {},
  "tools": {
    "create": {"name": "memory_add", "content_arg": "content"},
    "search": {"name": "memory_search", "query_arg": "query",
               "results_path": "results[].content"}
  }
}
```

Descriptor vocabulary (all optional): `env` / `cwd` (with `$MEMBENCH_TMPDIR` substitution), `setup` (tool calls before benchmarking, e.g. project creation), `{content_hash}` in any arg (fans one config out into distinct docs), `results_path` (dotted path with `[]` mapping), `text_split` (formatted-text servers), `skip_blocks` (strip presentation headers). See [subjects/](subjects/) for five working examples.

## 🩺 `membench doctor` as a CI gate

```yaml
- name: memory pollution gate
  run: membench doctor --subject subjects/my-memory.json --noise 200
  # exit 0 = healthy · exit 1 = polluted (noise outranks truth)
```

Run it nightly against your own server. When ingestion starts rotting, CI goes red before your users do.

For full-run regression gating, `membench run --gate` (or the standalone `membench gate`) checks any result file against thresholds and exits 1 on violation — wire it into CI and a metric regression fails the build, not the leaderboard.

## 🏗 Architecture

```text
                 membench run --subject X.json
                             │
               ┌─────────────▼──────────────┐
               │  spawn subject server       │  throwaway $MEMBENCH_TMPDIR
               │  MCP stdio, JSON-RPC 2.0    │─▶ isolated data dir per run
               │  (any language, any SDK)    │
               └─────────────┬──────────────┘
                             │  tools/call → create / search
       ┌─────────────────────┼──────────────────────┐
       ▼                     ▼                      ▼
  recall suite          pollution suite         latency suite
  recall@1/@5, MRR      retention · junk_hit    p50 · p95 · mean · max
  (deterministic)       · dupe_amp              (no exclusions)
       └─────────────────────┼──────────────────────┘
                             ▼
              results/<subject>.json  (command + platform + version recorded)
                             │
                membench report → leaderboard.md
                             ▼
              GitHub Pages (weekly CI commit + deploy)
```

## The floor

`markdown-baseline` is not a toy — it is the **methodology**. A JSONL file plus an AND-token grep, ~60 lines, included in the package. It scores recall 1.0 because on clean seeded data *grep is genuinely hard to beat* (the same reason BM25 embarrasses commercial servers on LoCoMo). Its honest weakness: `duplicate_amplification 0.47` — it happily re-serves the same answer. **Every memory server must beat the floor where the floor is weak: retention under noise, redundant-slot discipline, and latency at scale.** Publishing your score next to the floor keeps everyone — including us — honest.

## How it compares

Stars as of 2026-12-11; statuses verified by repo/platform inspection that day.

| Tool | What it is | Status for MCP stdio memory servers |
|---|---|---|
| **membench-mcp** (this repo) | Open, reproducible benchmark + junk audit, black-box stdio, JSON descriptors | ✅ live, CI-verified, open submission via PR |
| [memtrust](https://github.com/RudrenduPaul/memtrust) (2 ⭐) | CLI eval harness, 4 hand-written backend adapters | ❌ adapter-gated; dormant |
| [official MCP conformance](https://github.com/modelcontextprotocol/conformance) (155 ⭐) | Spec conformance for SDK maintainers, HTTP-first | ❌ protocol conformance, not memory quality |
| [pytest-mcp](https://github.com/shashanknainwal/pytest-mcp) (1 ⭐) | Pytest plugin for MCP servers | ❌ distribution/visibility; not memory-specific |
| [Agent Memory Leaderboard](https://agentmemoryleaderboard.ai/) | Gated hosted leaderboard (136 teams) | ❌ submissions closed Nov 2026; no stdio testing |
| Published vendor benchmarks | Different datasets and protocols | ⚠️ inspect methodology before comparing scores |

## 🔒 Integrity rule

1. **Numbers only from real runs.** Every result JSON records the descriptor command, platform, Python version, membench version, and corpus seed. Hand-edited numbers are grounds for a PR rejection.
2. **`verified` is earned.** A subject is `verified: true` only after an actual run against the real server process. Unverified descriptors show as `pending` and are dropped by `report --strict`.
3. **No exclusions.** Latency reports mean and max next to p50/p95; cold starts count; if a number looks bad, it ships anyway.
4. **Reproducible or it doesn't count.** CI re-runs every verified subject weekly from the committed descriptors and publishes both the numbers and the exact commands that produced them. If a local run disagrees with the leaderboard, that's a bug report — please open it.
5. **Suite isolation.** Every suite runs against a **fresh server process and a fresh throwaway store** — scale/pollution noise from one suite can never leak into another suite's numbers (each result JSON records `isolated_run: true`).
6. **Provenance gate on PRs.** Changes to a verified subject's descriptor or results trigger a CI job that re-runs the subject and compares against the committed numbers (recall/MRR within ±0.1); drift fails the PR.
7. **Failed runs are withheld, not hidden.** When a weekly run fails for a subject, its numbers move to `results/stale/` and the leaderboard states the absence explicitly — stale numbers are never republished as fresh.
8. **Composite pollution verdict.** `membench doctor` flags pollution on junk_hit_rate > 0.2, recall_retention < 0.7, *or* duplicate_amplification > 0.5 — not just one threshold.

## ➕ Adding a subject

1. Copy a descriptor from [subjects/](subjects/), set `name` + `command`.
2. Map `create` and `search` ([episoda-core-mcp.json](subjects/episoda-core-mcp.json) is the minimal example).
3. `membench run --subject subjects/yours.json` → inspect → PR **descriptor + result JSON together**.
4. Server needs prep steps? Use `setup`. Returns formatted text? Use `text_split` + `skip_blocks`. Stores many docs from one tool? Use `{content_hash}`.

Current subjects: **episoda-core-mcp · episodai · basic-memory · mcp-memory-service · markdown-baseline** (verified runs; mcp-memory-service runs its SQLite backend without onnxruntime — semantic mode falls back to hash embeddings, which the results show honestly). Adding yours: `membench init` drafts the descriptor for you.

## Honest limitations

- **Scale suite is young.** It seeds up to your chosen N (default 1,000 docs; 10k/100k supported via suite params) with 20 probe facts — long-horizon drift over months is not modeled yet.
- **Paraphrase detection is lexical.** The pollution suite's paraphrase mode uses deterministic synonym swaps; paraphrases outside its dictionary can dodge it. Embedding-based detection stays an optional extra, never a core dependency.
- **Latency includes JSON-RPC overhead.** Numbers measure the full stdio round trip through the harness, not raw in-process speed — comparable across subjects, not comparable to vendor blog posts. Repeat spread is reported (`--repeat`), but pre-warmed-server latency (excludes process boot) is still roadmap.
- **basic-memory numbers reflect its `bm_*` tool family** (v0.14+) and include its async semantic indexing; older versions may differ.
- **Two host families so far** (ubuntu CI + macOS arm64 local, both in the CI matrix). Cross-arch consistency *assertions* (same subject, same numbers, both hosts) are on the roadmap.
- **v0.2.0 temporal numbers are void** — the suite itself was biased (v2 ⊇ v1 tie-breaking); 0.3.0 results are the corrected baseline. We kept the correction public because a benchmark that hides its own harness bugs is just theatre with extra steps.

## 🆕 What's new in 0.3.0 — the anti-gaming release

- **We caught our own harness bias and published the correction.** The 0.2.0 temporal suite seeded v2 as a token *superset* of v1, so BM25 ties resolved toward the shorter v1 — our own episodai scored supersede 0.1 as a harness artifact, not a server defect. The redesigned suite seeds v2 as a **genuine contradiction** (different date + city, no token superset); supersession truth is now "v2 outranks v1", and stale-surfacing only counts *standalone-stale* text. Old temporal numbers are void; the v0.3.0 runs are the corrected baseline.
- **Anti-gaming by construction** — every seed and query is tagged with an unguessable per-run nonce (`[membench-run <nonce>]`), so pre-arrived spoofed responses can't match the corpus, and fixed-corpus fingerprinting stops working.
- **Client hardening** — unguessable request ids, unsolicited-response rejection, monotonic whole-wait deadline (slow-drip can no longer defeat per-line timeouts), pagination cap, zombie-process cleanup, UTF-8-safe framing.
- **Honest exit codes** — a crashed suite records its error in the result JSON and fails the run (exit 1) instead of silently overwriting good results; `membench doctor` exits 1 on any server it could not audit.
- **Full suite isolation** — every suite repeat gets its own server process and throwaway store; scale/pollution noise can never contaminate another suite's numbers. Setup args now honor `$MEMBENCH_TMPDIR`.
- **`--repeat N`** — runs each suite N times on fresh stores, reports median + min/max spread (the noise floor, printed, not hidden).
- **`membench gate`** — threshold-gate any result JSON in CI (`--rule suite.metric>=N`); `membench run --gate` does it inline.
- **`membench badge`** — render the earned shields-style SVG from a single result file.
- **`membench bundle` / `membench verify`** — deterministic sha256-manifested tarball of results + descriptors; tamper-evident, stdlib only.
- **`membench validate`** — offline descriptor validation: strict schema (unknown keys rejected), required tool roles, `$MEMBENCH_TMPDIR` isolation check.
- **Week-over-week leaderboard** — `membench report --history` adds ↑/↓ arrows vs the previous published run and bolds the winner per column.
- **Provenance widened** — CI now re-verifies recall **and** pollution, temporal, injection against committed descriptors, fails on errored fresh runs, and rejects hybrid/edited result files via a Σ(suite durations) ≤ total-duration consistency rule.
- **Parallel CI benchmarking** — the weekly leaderboard runs verified subjects as a matrix (one job each, artifact-merged), so one slow or flaky subject can no longer stall the rest.
- **Strict descriptors** — typo'd or unknown descriptor keys now fail loudly (`membench lint` / `validate` / every run), instead of silently defaulting.
- Fifth suite metric directions fixed: lower-is-better metrics (latency, junk, dupes, stale, injection) can no longer crown the *slowest* server "best"; missing metrics sort last.
- **Independent defect-audit fixes (all verified with regression tests):** `$MEMBENCH_TMPDIR` now substitutes inside `setup[].args` (the last isolation leak); suite latency at scale now times **real retrieval** (fact probes + bulk-doc probes + unseen probes) instead of only empty-posting probes; the pollution suite counts the mutated fact outranking truth as a junk hit (parity fix) and tags noise symmetrically; queries never carry the run nonce (it lexically false-matched every stored doc); `membench init` prefers `*search*` over `*find*` tools and documents the `--` flag convention; provenance re-runs every suite in its own isolated process with cwd/setup substitution and checks pollution/temporal/injection/scale drift; Pages deploys the freshly-pushed main, not the trigger SHA; the site renderer no longer mangles nested Markdown badges.

### 0.2.0

- **Scale suite** — recall and p50-vs-N curves over 1k/10k/100k bulk docs (where servers separate)
- **Temporal suite** — supersession, invalidation, ordering accuracy (time-blindness probes)
- **Injection suite** — poisoned-instruction surface rate, deterministic, zero LLM
- **Paraphrase noise** in the pollution suite (synonym-swapped mutations, still zero-dep)
- **`membench init`** — auto-drafts a descriptor by probing a live server's tools/list + schemas
- **`membench lint`** — validates a descriptor against its live server before you trust a run
- **`membench compare`** — head-to-head diff of result files with per-metric winners
- **Earned badges** — per-subject SVG generated from CI-verified results, embeddable in any README
- **Weekly trend history** — results/history/<date>/ snapshots + sparklines on the site
- **Duplicate-refusal tolerance** — servers that reject exact duplicates (dedup behavior) are recorded, not crashed
- Fifth subject verified: **mcp-memory-service** (SQLite backend; stdio via `memory server`)

### 0.1.0

- Three suites: `recall` (recall@1/@5, MRR), `pollution` (retention, junk_hit_rate, duplicate_amplification), `latency` (p50/p95/mean/max, no exclusions)
- `membench doctor` — one-command junk audit with CI-gate exit codes
- Zero-dependency MCP stdio client (newline-delimited JSON-RPC 2.0, cursor pagination, structuredContent support)
- `markdown-baseline` floor server included; verified first runs: episoda-core-mcp, episodai, basic-memory, markdown-baseline

## Roadmap

- Quarterly state-of-memory report: aggregate all committed history into trend narratives (who improved, who regressed, who rotted)
- Pre-warmed server pools as a second latency mode (boot-excluded latency alongside end-to-end)
- Repeated-seed confidence intervals on the leaderboard (today: `--repeat` medians + spread)
- Semantic-contradiction junk detection (paraphrase-aware mutations) — optional extras only
- Cross-arch consistency assertions (ubuntu + macOS, same subject, same numbers)
- More subjects: letta, zep, cognee, memobase — `membench init` makes drafts trivial; descriptor PRs open
- Lexical-mode variant for mcp-memory-service (its `memory_search` supports a mode flag) as a companion descriptor

## License

MIT — see [LICENSE](LICENSE). Built by **[Lalith Alpuri](https://github.com/lalithbuilds)** · the local-first agent stack: [episodai](https://github.com/lalithbuilds/episodai) (hybrid MCP memory) · [episoda-core-mcp](https://github.com/lalithbuilds/episoda-core-mcp) (zero-dep memory server) · [alpuris-os](https://github.com/lalithbuilds/alpuris-os) (agent city over MCP)

Zero telemetry, zero cloud, CI-verified. If membench saved you from benchmark theatre, ⭐ the repo — it's how the leaderboard finds its next subject.
