# membench-mcp leaderboard

All numbers produced by `membench run` in CI against real server processes.
A checkmark means the run is reproducible from the committed descriptor + CI log.

_Last updated: 2026-12-12 06:11 UTC_

## recall

↑/↓ = change vs previous published run · **bold** = best in column

| subject | recall_at_1 | recall_at_5 | mrr_at_5 | verified |
|---|---|---|---|---|
| [basic-memory](subjects/basic-memory.json) | **1 ≈** | **1 ≈** | **1 ≈** | yes |
| [episoda-core-mcp](subjects/episoda-core-mcp.json) | 1 ≈ | 1 ≈ | 1 ≈ | yes |
| [episodai](subjects/episodai.json) | 1 ≈ | 1 ≈ | 1 ≈ | yes |
| [markdown-baseline](subjects/markdown-baseline.json) | 1 ≈ | 1 ≈ | 1 ≈ | yes |
| [mcp-memory-service](subjects/mcp-memory-service.json) | 0 ≈ | 0.2 ≈ | 0.0642 ≈ | yes |

## pollution

↑/↓ = change vs previous published run · **bold** = best in column

| subject | recall_retention | junk_hit_rate | duplicate_amplification | verified |
|---|---|---|---|---|
| [basic-memory](subjects/basic-memory.json) | **1 ≈** | **0 ≈** | **0 ≈** | yes |
| [episoda-core-mcp](subjects/episoda-core-mcp.json) | 1 ≈ | 0.6667 ≈ | 0 ≈ | yes |
| [episodai](subjects/episodai.json) | 1 ≈ | 0 ≈ | 0 ≈ | yes |
| [markdown-baseline](subjects/markdown-baseline.json) | 1 ≈ | 0 ≈ | 0.2667 ≈ | yes |
| [mcp-memory-service](subjects/mcp-memory-service.json) | 0.25 ≈ | 0.0667 ≈ | 0 ≈ | yes |

## latency

↑/↓ = change vs previous published run · **bold** = best in column

| subject | search_p50_ms | search_p95_ms | verified |
|---|---|---|---|
| [markdown-baseline](subjects/markdown-baseline.json) | **0.415 ≈** | **0.454 ≈** | yes |
| [episoda-core-mcp](subjects/episoda-core-mcp.json) | 2.41 ≈ | 9.458 ≈ | yes |
| [episodai](subjects/episodai.json) | 4.829 ≈ | 5.909 ≈ | yes |
| [mcp-memory-service](subjects/mcp-memory-service.json) | 8.497 ≈ | 10.71 ≈ | yes |
| [basic-memory](subjects/basic-memory.json) | 23.34 ≈ | 46.05 ≈ | yes |

## scale

↑/↓ = change vs previous published run · **bold** = best in column

| subject | recall_at_5 | search_p50_ms | search_p95_ms | verified |
|---|---|---|---|---|
| [basic-memory](subjects/basic-memory.json) | **1 ≈** | 36.56 ≈ | 39.53 ≈ | yes |
| [episoda-core-mcp](subjects/episoda-core-mcp.json) | 1 ≈ | 3.56 ≈ | 4.605 ≈ | yes |
| [episodai](subjects/episodai.json) | 1 ≈ | **89.75 ≈** | **92.94 ≈** | yes |
| [markdown-baseline](subjects/markdown-baseline.json) | 1 ≈ | 5.973 ≈ | 6.203 ≈ | yes |
| [mcp-memory-service](subjects/mcp-memory-service.json) | 0 ≈ | 9.724 ≈ | 10.54 ≈ | yes |

## temporal

↑/↓ = change vs previous published run · **bold** = best in column

| subject | supersede_accuracy | stale_surfacing | invalidation_accuracy | ordering_accuracy | verified |
|---|---|---|---|---|---|
| [episodai](subjects/episodai.json) | **1 ≈** | **0 ≈** | **1 ≈** | 0.12 ≈ | yes |
| [markdown-baseline](subjects/markdown-baseline.json) | 1 ≈ | 0 ≈ | 1 ≈ | **1 ≈** | yes |
| [mcp-memory-service](subjects/mcp-memory-service.json) | 0.08 ≈ | 0.04 ≈ | 0.4 ≈ | 0.12 ≈ | yes |
| [basic-memory](subjects/basic-memory.json) | 0 ≈ | 0 ≈ | 1 ≈ | 0.32 ≈ | yes |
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
