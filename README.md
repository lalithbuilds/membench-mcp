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
| ☣️ **Pollution suite** | Injects mutated near-duplicates (wrong dates, negations, reroutes), pure junk strings, and exact duplicates; measures `recall_retention` (before→after noise), `junk_hit_rate` (wrong facts in top-3), `duplicate_amplification` (redundant top-5 slots). |
| ⏱ **Latency suite** | Raw p50 / p95 / mean / max over searches and creates. Cold starts included. No exclusions, no warmup runs. |
| 🩺 **`membench doctor`** | One-command junk audit of any running MCP server. Exit 1 = polluted → CI gate. |
| 📊 **Leaderboard** | PR-able JSON results → Markdown → styled HTML on GitHub Pages, regenerated weekly by CI. |
| 🔌 **Declarative descriptors** | `command`, `env`, `setup` calls, `{content_hash}` fan-out, `results_path`, `text_split`, `skip_blocks` — the entire adapter story in one file. |
| 🪶 **Zero dependencies** | `pip install membench-mcp` pulls nothing but Python itself. |
| 🛡 **Isolation guarantee** | Throwaway `$MEMBENCH_TMPDIR` per run; the harness structurally cannot touch a live store. |

## CI-verified first run

All four subjects, ubuntu-latest / Python 3.12, membench 0.1.0, fixed corpus `seed=42`-equivalent (`fixed-corpus-v1`), 2026-12-11. Every number below is taken verbatim from the committed [results/](results/) JSONs; CI re-runs everything weekly and commits fresh files.

| subject | recall@1 | recall@5 | MRR@5 | retention | junk_hit | dupe_amp | search p50 | search p95 | create p50 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| [episoda-core-mcp](https://github.com/lalithbuilds/episoda-core-mcp) | 1.0 | 1.0 | 1.0 | 1.0 | 0.0 | **0.0** | **1.94 ms** | 2.25 ms | 1.69 ms |
| [episodai](https://github.com/lalithbuilds/episodai) | 1.0 | 1.0 | 1.0 | 1.0 | 0.0 | 0.467 | 9.58 ms | 11.76 ms | 1.52 ms |
| [basic-memory](https://github.com/basicmachines-co/basic-memory) | 1.0 | 1.0 | 1.0 | 1.0 | 0.0 | 0.0 | 28.59 ms | 63.36 ms | 164.1 ms |
| markdown-baseline (the floor) | 1.0 | 1.0 | 1.0 | 1.0 | 0.0 | 0.467 | 0.75 ms | 0.80 ms | 0.06 ms |

Read it honestly: **on clean data, everyone — including a 60-line grep — recalls everything.** That is precisely why single-number marketing claims are worthless. The signal shows under pollution (redundant top-5 slots) and at scale — and that's what the leaderboard tracks over time.

Live: <https://lalithbuilds.github.io/membench-mcp/leaderboard.html> · Raw: [results/](results/) · Reproduce: the descriptor command is recorded inside every result file.

## 🚀 Quickstart (Verified)

```bash
pip install membench-mcp

# full benchmark: three suites, isolated store, JSON result
membench run --subject subjects/episoda-core-mcp.json --out results/core.json

# the junk audit (the mem0 #4573 replay, one command)
membench doctor --subject subjects/episodai.json --noise 200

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

## ➕ Adding a subject

1. Copy a descriptor from [subjects/](subjects/), set `name` + `command`.
2. Map `create` and `search` ([episoda-core-mcp.json](subjects/episoda-core-mcp.json) is the minimal example).
3. `membench run --subject subjects/yours.json` → inspect → PR **descriptor + result JSON together**.
4. Server needs prep steps? Use `setup`. Returns formatted text? Use `text_split` + `skip_blocks`. Stores many docs from one tool? Use `{content_hash}`.

Current subjects: **episoda-core-mcp · episodai · basic-memory** (verified) · **mcp-memory-service** (descriptor pending — the PyPI entry doesn't start under a bare command yet; [PRs welcome](https://github.com/lalithbuilds/membench-mcp/issues)) · **markdown-baseline** (the floor).

## Honest limitations

- **Small-N day-one corpus.** The recall suite seeds 20 facts (30 max) and pollution injects 60–200 docs. This measures *precision of memory at small scale*, not million-memory scale behavior. Scale suites are on the roadmap.
- **No semantic-junk detection yet.** The pollution suite detects mutated facts and exact duplicates; paraphrased contradictions that dodge token matching are a roadmap item.
- **Latency includes JSON-RPC overhead.** Numbers measure the full stdio round trip through the harness, not raw in-process speed — comparable across subjects, not comparable to vendor blog posts.
- **basic-memory numbers reflect its `bm_*` tool family** (v0.14+) and include its async semantic indexing; older versions may differ.
- **mcp-memory-service descriptor is unverified** — its PyPI entry doesn't launch under a plain command today; the descriptor is a best-effort draft marked `pending`.
- **One host family so far** (ubuntu CI + macOS arm64 local). Cross-arch consistency checks are on the roadmap.

## 🆕 What's new in 0.1.0

- Three suites: `recall` (recall@1/@5, MRR), `pollution` (retention, junk_hit_rate, duplicate_amplification), `latency` (p50/p95/mean/max, no exclusions)
- `membench doctor` — one-command junk audit with CI-gate exit codes
- Zero-dependency MCP stdio client (newline-delimited JSON-RPC 2.0, cursor pagination, structuredContent support, server-request answering so no server can deadlock the harness)
- Declarative subject descriptors: `env`/`cwd`/`setup`/`{content_hash}`/`results_path`/`text_split`/`skip_blocks`
- `markdown-baseline` floor server included
- Verified first runs: episoda-core-mcp, episodai, basic-memory, markdown-baseline
- Weekly CI benchmark → leaderboard.md → GitHub Pages; PR-able results

## Roadmap

- Scale suites (1k → 100k memories) with the same determinism discipline
- Semantic-contradiction junk detection (paraphrase-aware mutations)
- Cross-arch consistency runs (ubuntu + macOS + arm64 CI matrix)
- Descriptor registry validation (`membench lint subjects/*.json`)
- More subjects: letta, zep, cognee, memobase — descriptor PRs open

## License

MIT — see [LICENSE](LICENSE). Built by **[Lalith Alpuri](https://github.com/lalithbuilds)** · the local-first agent stack: [episodai](https://github.com/lalithbuilds/episodai) (hybrid MCP memory) · [episoda-core-mcp](https://github.com/lalithbuilds/episoda-core-mcp) (zero-dep memory server) · [alpuris-os](https://github.com/lalithbuilds/alpuris-os) (agent city over MCP)

Zero telemetry, zero cloud, CI-verified. If membench saved you from benchmark theatre, ⭐ the repo — it's how the leaderboard finds its next subject.
