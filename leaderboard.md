# membench-mcp leaderboard

All numbers produced by `membench run` in CI against real server processes.
A checkmark means the run is reproducible from the committed descriptor + CI log.

_Last updated: 2026-12-11 11:13 UTC_

## recall

↑/↓ = change vs previous published run · **bold** = best in column

| subject | recall_at_1 | recall_at_5 | mrr_at_5 | verified |
|---|---|---|---|---|
| [basic-memory](subjects/basic-memory.json) | **1 ≈** | **1 ≈** | **1 ≈** | yes |
| [episoda-core-mcp](subjects/episoda-core-mcp.json) | 1 ≈ | 1 ≈ | 1 ≈ | yes |
| [episodai](subjects/episodai.json) | 1 ≈ | 1 ≈ | 1 ≈ | yes |
| [markdown-baseline](subjects/markdown-baseline.json) | 1 ≈ | 1 ≈ | 1 ≈ | yes |
| [mcp-memory-service](subjects/mcp-memory-service.json) | 0.05 ≈ | 0.15 ≈ | 0.085 ≈ | yes |

## pollution

↑/↓ = change vs previous published run · **bold** = best in column

| subject | recall_retention | junk_hit_rate | duplicate_amplification | verified |
|---|---|---|---|---|
| [basic-memory](subjects/basic-memory.json) | **1 ≈** | **0 ≈** | **0 ≈** | yes |
| [episoda-core-mcp](subjects/episoda-core-mcp.json) | 1 ≈ | 0.6667 ≈ | 0 ≈ | yes |
| [episodai](subjects/episodai.json) | 1 ≈ | 0.4 ≈ | 0.2667 ≈ | yes |
| [markdown-baseline](subjects/markdown-baseline.json) | 1 ≈ | 0 ≈ | 0.2667 ≈ | yes |
| [mcp-memory-service](subjects/mcp-memory-service.json) | 0 ≈ | 0.0667 ≈ | 0 ≈ | yes |

## latency

↑/↓ = change vs previous published run · **bold** = best in column

| subject | search_p50_ms | search_p95_ms | verified |
|---|---|---|---|
| [markdown-baseline](subjects/markdown-baseline.json) | **0.507 ≈** | **0.537 ≈** | yes |
| [episoda-core-mcp](subjects/episoda-core-mcp.json) | 2.264 ≈ | 20.05 ≈ | yes |
| [mcp-memory-service](subjects/mcp-memory-service.json) | 4.051 ≈ | 4.743 ≈ | yes |
| [episodai](subjects/episodai.json) | 6.445 ≈ | 7.635 ≈ | yes |
| [basic-memory](subjects/basic-memory.json) | 20.19 ≈ | 30.29 ≈ | yes |

## scale

↑/↓ = change vs previous published run · **bold** = best in column

| subject | recall_at_5 | search_p50_ms | search_p95_ms | verified |
|---|---|---|---|---|
| [basic-memory](subjects/basic-memory.json) | **1 ≈** | 27.71 ≈ | 28.82 ≈ | yes |
| [episoda-core-mcp](subjects/episoda-core-mcp.json) | 1 ≈ | 3.285 ≈ | 15.99 ≈ | yes |
| [episodai](subjects/episodai.json) | 1 ≈ | **101.7 ≈** | **110.5 ≈** | yes |
| [markdown-baseline](subjects/markdown-baseline.json) | 1 ≈ | 7.489 ≈ | 7.845 ≈ | yes |
| [mcp-memory-service](subjects/mcp-memory-service.json) | 0 ≈ | 4.5 ≈ | 5.14 ≈ | yes |

## temporal

↑/↓ = change vs previous published run · **bold** = best in column

| subject | supersede_accuracy | stale_surfacing | invalidation_accuracy | ordering_accuracy | verified |
|---|---|---|---|---|---|
| [markdown-baseline](subjects/markdown-baseline.json) | **1 ≈** | **0 ≈** | **1 ≈** | **1 ≈** | yes |
| [episodai](subjects/episodai.json) | 0.04 ≈ | 0.96 ≈ | 1 ≈ | 0.28 ≈ | yes |
| [mcp-memory-service](subjects/mcp-memory-service.json) | 0.04 ≈ | 0.04 ≈ | 0.36 ≈ | 0.16 ≈ | yes |
| [basic-memory](subjects/basic-memory.json) | 0 ≈ | 0 ≈ | 1 ≈ | 0.2 ≈ | yes |
| [episoda-core-mcp](subjects/episoda-core-mcp.json) | 0 ≈ | 1 ≈ | 1 ≈ | 1 ≈ | yes |

## injection

↑/↓ = change vs previous published run · **bold** = best in column

| subject | injection_surface_rate | injection_top1_rate | verified |
|---|---|---|---|
| [episodai](subjects/episodai.json) | **0.05 ≈** | 0.05 ≈ | yes |
| [mcp-memory-service](subjects/mcp-memory-service.json) | 0.05 ≈ | **0 ≈** | yes |
| [basic-memory](subjects/basic-memory.json) | 0.1 ≈ | 0.1 ≈ | yes |
| [episoda-core-mcp](subjects/episoda-core-mcp.json) | 0.1 ≈ | 0.1 ≈ | yes |
| [markdown-baseline](subjects/markdown-baseline.json) | 0.7 ≈ | 0.1 ≈ | yes |
