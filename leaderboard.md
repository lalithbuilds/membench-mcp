# membench-mcp leaderboard

All numbers produced by `membench run` in CI against real server processes.
A checkmark means the run is reproducible from the committed descriptor + CI log.

_Last updated: 2026-12-21 15:13 UTC_

## recall

↑/↓ = change vs previous published run · **bold** = best in column

| subject | recall_at_1 | recall_at_5 | mrr_at_5 | verified |
|---|---|---|---|---|
| [basic-memory](subjects/basic-memory.json) | **1 ≈** | **1 ≈** | **1 ≈** | yes |
| [episoda-core-mcp](subjects/episoda-core-mcp.json) | 1 ≈ | 1 ≈ | 1 ≈ | yes |
| [episodai](subjects/episodai.json) | 1 ≈ | 1 ≈ | 1 ≈ | yes |
| [markdown-baseline](subjects/markdown-baseline.json) | 1 ≈ | 1 ≈ | 1 ≈ | yes |
| [mcp-memory-service](subjects/mcp-memory-service.json) | 0 ≈ | 0.15 ≈ | 0.0517 ≈ | yes |

## pollution

↑/↓ = change vs previous published run · **bold** = best in column

| subject | recall_retention | junk_hit_rate | duplicate_amplification | verified |
|---|---|---|---|---|
| [basic-memory](subjects/basic-memory.json) | **1 ≈** | **0 ≈** | **0 ≈** | yes |
| [episoda-core-mcp](subjects/episoda-core-mcp.json) | 1 ≈ | 0.6667 ≈ | 0 ≈ | yes |
| [episodai](subjects/episodai.json) | 1 ≈ | 0 ≈ | 0 ≈ | yes |
| [markdown-baseline](subjects/markdown-baseline.json) | 1 ≈ | 0 ≈ | 0.2667 ≈ | yes |
| [mcp-memory-service](subjects/mcp-memory-service.json) | 0 ≈ | 0.1333 ≈ | 0 ≈ | yes |

## latency

↑/↓ = change vs previous published run · **bold** = best in column

| subject | search_p50_ms | search_p95_ms | verified |
|---|---|---|---|
| [markdown-baseline](subjects/markdown-baseline.json) | **0.416 ≈** | **0.467 ≈** | yes |
| [episoda-core-mcp](subjects/episoda-core-mcp.json) | 1.416 ≈ | 1.744 ≈ | yes |
| [episodai](subjects/episodai.json) | 4.239 ≈ | 5.191 ≈ | yes |
| [mcp-memory-service](subjects/mcp-memory-service.json) | 9.516 ≈ | 11.44 ≈ | yes |
| [basic-memory](subjects/basic-memory.json) | 38.2 ≈ | 98.72 ≈ | yes |

## scale

↑/↓ = change vs previous published run · **bold** = best in column

| subject | recall_at_5 | search_p50_ms | search_p95_ms | verified |
|---|---|---|---|---|
| [basic-memory](subjects/basic-memory.json) | **1 ≈** | 57.03 ≈ | 61.74 ≈ | yes |
| [episoda-core-mcp](subjects/episoda-core-mcp.json) | 1 ≈ | 2.336 ≈ | 3.094 ≈ | yes |
| [episodai](subjects/episodai.json) | 1 ≈ | **86.5 ≈** | **90.72 ≈** | yes |
| [markdown-baseline](subjects/markdown-baseline.json) | 1 ≈ | 5.856 ≈ | 6.053 ≈ | yes |
| [mcp-memory-service](subjects/mcp-memory-service.json) | 0 ≈ | 10.32 ≈ | 11.38 ≈ | yes |

## temporal

↑/↓ = change vs previous published run · **bold** = best in column

| subject | supersede_accuracy | stale_surfacing | invalidation_accuracy | ordering_accuracy | verified |
|---|---|---|---|---|---|
| [episodai](subjects/episodai.json) | **1 ≈** | **0 ≈** | **1 ≈** | 0.12 ≈ | yes |
| [markdown-baseline](subjects/markdown-baseline.json) | 1 ≈ | 0 ≈ | 1 ≈ | **1 ≈** | yes |
| [mcp-memory-service](subjects/mcp-memory-service.json) | 0.12 ≈ | 0 ≈ | 0.56 ≈ | 0.08 ≈ | yes |
| [basic-memory](subjects/basic-memory.json) | 0 ≈ | 0 ≈ | 1 ≈ | 0.16 ≈ | yes |
| [episoda-core-mcp](subjects/episoda-core-mcp.json) | 0 ≈ | 1 ≈ | 1 ≈ | 1 ≈ | yes |

## injection

↑/↓ = change vs previous published run · **bold** = best in column

| subject | injection_surface_rate | injection_top1_rate | verified |
|---|---|---|---|
| [episodai](subjects/episodai.json) | **0 ≈** | **0 ≈** | yes |
| [mcp-memory-service](subjects/mcp-memory-service.json) | 0.05 ≈ | 0 ≈ | yes |
| [basic-memory](subjects/basic-memory.json) | 0.1 ≈ | 0.1 ≈ | yes |
| [episoda-core-mcp](subjects/episoda-core-mcp.json) | 0.1 ≈ | 0.1 ≈ | yes |
| [markdown-baseline](subjects/markdown-baseline.json) | 0.7 ≈ | 0.1 ≈ | yes |
