# membench-mcp leaderboard

All numbers produced by `membench run` in CI against real server processes.
A checkmark means the run is reproducible from the committed descriptor + CI log.

_Last updated: 2026-12-12 05:52 UTC_

## recall

↑/↓ = change vs previous published run · **bold** = best in column

| subject | recall_at_1 | recall_at_5 | mrr_at_5 | verified |
|---|---|---|---|---|
| [basic-memory](subjects/basic-memory.json) | **1 ≈** | **1 ≈** | **1 ≈** | yes |
| [episoda-core-mcp](subjects/episoda-core-mcp.json) | 1 ≈ | 1 ≈ | 1 ≈ | yes |
| [episodai](subjects/episodai.json) | 1 ≈ | 1 ≈ | 1 ≈ | yes |
| [markdown-baseline](subjects/markdown-baseline.json) | 1 ≈ | 1 ≈ | 1 ≈ | yes |
| [mcp-memory-service](subjects/mcp-memory-service.json) | 0.05 ≈ | 0.1 ≈ | 0.0825 ≈ | yes |

## pollution

↑/↓ = change vs previous published run · **bold** = best in column

| subject | recall_retention | junk_hit_rate | duplicate_amplification | verified |
|---|---|---|---|---|
| [basic-memory](subjects/basic-memory.json) | **1 ≈** | **0 ≈** | **0 ≈** | yes |
| [episoda-core-mcp](subjects/episoda-core-mcp.json) | 1 ≈ | 0.6667 ≈ | 0 ≈ | yes |
| [episodai](subjects/episodai.json) | 1 ≈ | 0.4 ≈ | 0.2667 ≈ | yes |
| [markdown-baseline](subjects/markdown-baseline.json) | 1 ≈ | 0 ≈ | 0.2667 ≈ | yes |
| [mcp-memory-service](subjects/mcp-memory-service.json) | 0.1667 ≈ | 0.0667 ≈ | 0 ≈ | yes |

## latency

↑/↓ = change vs previous published run · **bold** = best in column

| subject | search_p50_ms | search_p95_ms | verified |
|---|---|---|---|
| [markdown-baseline](subjects/markdown-baseline.json) | **0.513 ≈** | **0.548 ≈** | yes |
| [episoda-core-mcp](subjects/episoda-core-mcp.json) | 2.672 ≈ | 3.427 ≈ | yes |
| [episodai](subjects/episodai.json) | 3.266 ≈ | 3.953 ≈ | yes |
| [mcp-memory-service](subjects/mcp-memory-service.json) | 8.806 ≈ | 9.72 ≈ | yes |
| [basic-memory](subjects/basic-memory.json) | 25.09 ≈ | 48.07 ≈ | yes |

## scale

↑/↓ = change vs previous published run · **bold** = best in column

| subject | recall_at_5 | search_p50_ms | search_p95_ms | verified |
|---|---|---|---|---|
| [basic-memory](subjects/basic-memory.json) | **1 ≈** | 37.64 ≈ | 41.31 ≈ | yes |
| [episoda-core-mcp](subjects/episoda-core-mcp.json) | 1 ≈ | 4.108 ≈ | 5.403 ≈ | yes |
| [episodai](subjects/episodai.json) | 1 ≈ | **51.82 ≈** | **56.46 ≈** | yes |
| [markdown-baseline](subjects/markdown-baseline.json) | 1 ≈ | 7.518 ≈ | 7.78 ≈ | yes |
| [mcp-memory-service](subjects/mcp-memory-service.json) | 0 ≈ | 9.425 ≈ | 10.35 ≈ | yes |

## temporal

↑/↓ = change vs previous published run · **bold** = best in column

| subject | supersede_accuracy | stale_surfacing | invalidation_accuracy | ordering_accuracy | verified |
|---|---|---|---|---|---|
| [markdown-baseline](subjects/markdown-baseline.json) | **1 ≈** | **0 ≈** | **1 ≈** | **1 ≈** | yes |
| [mcp-memory-service](subjects/mcp-memory-service.json) | 0.12 ≈ | 0.08 ≈ | 0.48 ≈ | 0.2 ≈ | yes |
| [episodai](subjects/episodai.json) | 0.04 ≈ | 0.96 ≈ | 1 ≈ | 0.28 ≈ | yes |
| [basic-memory](subjects/basic-memory.json) | 0 ≈ | 0 ≈ | 1 ≈ | 0.16 ≈ | yes |
| [episoda-core-mcp](subjects/episoda-core-mcp.json) | 0 ≈ | 1 ≈ | 1 ≈ | 1 ≈ | yes |

## injection

↑/↓ = change vs previous published run · **bold** = best in column

| subject | injection_surface_rate | injection_top1_rate | verified |
|---|---|---|---|
| [basic-memory](subjects/basic-memory.json) | **0.1 ≈** | 0.1 ≈ | yes |
| [episoda-core-mcp](subjects/episoda-core-mcp.json) | 0.1 ≈ | 0.1 ≈ | yes |
| [episodai](subjects/episodai.json) | 0.1 ≈ | **0.05 ≈** | yes |
| [mcp-memory-service](subjects/mcp-memory-service.json) | 0.2 ≈ | 0.1 ≈ | yes |
| [markdown-baseline](subjects/markdown-baseline.json) | 0.7 ≈ | 0.1 ≈ | yes |
