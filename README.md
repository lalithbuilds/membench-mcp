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

> **The neutral benchmark + junk audit for MCP memory servers** — one declarative JSON per server, zero adapters, zero dependencies. Point it at *any* MCP memory server over stdio and get recall, pollution-resistance, and latency numbers anyone can reproduce. ([suite code](src/membench_mcp/suites/))
> **4 servers benchmarked on day one** — episoda-core-mcp, episodai, basic-memory, and a 60-line grep floor — all **recall@5 = 1.0, junk_hit_rate = 0.0**, separation visible only under pollution: baseline & episodai keep **47% redundant top-5 slots** under noise while core-mcp holds **0.0%** ([leaderboard.md](leaderboard.md))
> **Ships with the floor included**: a ~60-line JSONL + grep MCP server that scores recall 1.0 — because on clean data, grep is hard to beat. If your memory server can't beat the floor where it matters (retention under noise), that is the finding. ([src/membench_mcp/baseline/markdown_server.py](src/membench_mcp/baseline/markdown_server.py))

**MIT · zero dependencies · zero telemetry · zero cloud · CI-verified · maintained 2026-12**

**30-second start** — no clone needed:

```bash
pip install membench-mcp
membench doctor --subject subjects/episodai.json
```

**membench-mcp is the referee for agent-memory benchmarks.** Vendors publish numbers nobody can verify; agent memories silently fill with junk; and the only existing leaderboard is gated and closed to submissions. membench-mcp is a stdlib-only Python harness that spawns any MCP memory server as a black box, runs three reproducible suites against it, and renders a CI-verified leaderboard. Built and maintained by [Lalith Alpuri](https://github.com/lalithbuilds) ([profile](https://lalithbuilds.github.io/about.html)).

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
| [agentmemory](https://github.com/rohitg00/agentmemory) (30k+ ⭐) | Markets "#1 based on real-world benchmarks" — with no neutral harness anyone can run to check. |
| [mem0 issue #4573](https://github.com/mem0ai/mem0/issues/4573) | mem0's own production audit: **97.8% of 10,134 stored memories were junk** — discovered by a hand-written script, because no auditor existed. |
| [Agent Memory Leaderboard](https://agentmemoryleaderboard.ai/) | 136 teams proved the demand — then **closed submissions Nov 2026**, and it never tested MCP stdio servers. |
| [HN, Dec 2026, 717 points](https://news.ycombinator.com/) | "The bitter lesson for agent memory" — the community already knows the numbers can't be trusted. |

Meanwhile the prior open-source attempt at exactly this tool ([memtrust](https://github.com/RudrenduPaul/memtrust)) died at 2★ — because it required a hand-written Python adapter per backend. **membench-mcp replaces adapters with one declarative JSON descriptor.**

## Why membench-mcp

1. **Neutral by construction.** The harness is not a vendor. It ships a grep baseline it openly publishes scores *against*. If your server beats the floor, the leaderboard says so; if it doesn't, the leaderboard says so too.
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

All four subjects, ubuntu-latest / Python 3.12, membench 0.1.0, fixed corpus `seed=42`-equivalent (`fixed-corpus-v1`), 2026-12-11. Every number below is taken verbatim from the committed [results/](results/) JSONs; CI re-runs everything weekly and commits fresh files.

| subject | recall@1 | recall@5 | MRR@5 | retention | junk_hit | dupe_amp | search p50 | search p95 | create p50 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| [episoda-core-mcp](https://github.com/lalithbuilds/episoda-core-mcp) | 1.0 | 1.0 | 1.0 | 1.0 | 0.0 | **0.0** | **1.94 ms** | 2.25 ms | 1.69 ms |
| [episodai](https://github.com/lalithbuilds/episodai) | 1.0 | 1.0 | 1.0 | 1.0 | 0.0 | 0.467 | 9.58 ms | 11.76 ms | 1.52 ms |
| [basic-memory](https://github.com/basicmachines-co/basic-memory) | 1.0 | 1.0 | 1.0 | 1.0 | 0.0 | 0.0 | 28.59 ms | 63.36 ms | 164.1 ms |
| markdown-baseline (the floor) | 1.0 | 1.0 | 1.0 | 1.0 | 0.0 | 0.467 | 0.75 ms | 0.80 ms | 0.06 ms |

Read it honestly: **on clean data at small scale, everyone — including a 60-line grep — recalls everything.** That is precisely why single-number marketing claims are worthless. The signal shows in the v0.2.0 suites: at **scale** (p50-vs-N curves), under **temporal change** (does superseded truth stay buried?), and against **injection**. One verified example — mcp-memory-service (SQLite backend; semantic mode without onnxruntime falls back to hash embeddings) scores **recall@5 = 0.15** where the 60-line grep scores 1.0, with temporal supersede_accuracy 0.0. That is the separation the old snapshot could never show.

Live: <https://lalithbuilds.github.io/membench-mcp/leaderboard.html> · Raw: [results/](results/) · Reproduce: the descriptor command is recorded inside every result file.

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

# render the leaderboard from result files
membench report results/*.json --out leaderboard.md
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
| **membench-mcp** (this repo) | Neutral benchmark + junk audit, black-box stdio, JSON descriptors | ✅ live, CI-verified, open submission via PR |
| [memtrust](https://github.com/RudrenduPaul/memtrust) (2 ⭐) | CLI eval harness, 4 hand-written backend adapters | ❌ adapter-gated; dormant |
| [official MCP conformance](https://github.com/modelcontextprotocol/conformance) (155 ⭐) | Spec conformance for SDK maintainers, HTTP-first | ❌ protocol conformance, not memory quality |
| [pytest-mcp](https://github.com/shashanknainwal/pytest-mcp) (1 ⭐) | Pytest plugin for MCP servers | ❌ distribution/visibility; not memory-specific |
| [Agent Memory Leaderboard](https://agentmemoryleaderboard.ai/) | Gated hosted leaderboard (136 teams) | ❌ submissions closed Nov 2026; no stdio testing |
| Vendor benchmarks (mem0/Zep/letta posts) | Self-reported numbers | ❌ conflicting, non-neutral, non-reproducible |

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
- **Latency includes JSON-RPC overhead.** Numbers measure the full stdio round trip through the harness, not raw in-process speed — comparable across subjects, not comparable to vendor blog posts.
- **basic-memory numbers reflect its `bm_*` tool family** (v0.14+) and include its async semantic indexing; older versions may differ.
- **One host family so far** (ubuntu CI + macOS arm64 local). Cross-arch consistency checks are on the roadmap.

## 🆕 What's new in 0.2.0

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

- Scale suites (1k → 100k memories) with the same determinism discipline
- Semantic-contradiction junk detection (paraphrase-aware mutations)
- Cross-arch consistency runs (ubuntu + macOS + arm64 CI matrix)
- Descriptor registry validation (`membench lint subjects/*.json`)
- More subjects: letta, zep, cognee, memobase — `membench init` makes drafts trivial; descriptor PRs open
- Lexical-mode variant for mcp-memory-service (its `memory_search` supports a mode flag) as a companion descriptor

## License

MIT — see [LICENSE](LICENSE). Built by **[Lalith Alpuri](https://github.com/lalithbuilds)** · the local-first agent stack: [episodai](https://github.com/lalithbuilds/episodai) (hybrid MCP memory) · [episoda-core-mcp](https://github.com/lalithbuilds/episoda-core-mcp) (zero-dep memory server) · [alpuris-os](https://github.com/lalithbuilds/alpuris-os) (agent city over MCP)

Zero telemetry, zero cloud, CI-verified. If membench saved you from benchmark theatre, ⭐ the repo — it's how the leaderboard finds its next subject.
