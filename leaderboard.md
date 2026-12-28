# membench-mcp leaderboard

All numbers produced by `membench run` in CI against real server processes.
A checkmark means the run is reproducible from the committed descriptor + CI log.

_Last updated: 2026-12-28 16:29 UTC_

## recall

↑/↓ = change vs previous published run · **bold** = best in column

| subject | recall_at_1 | recall_at_5 | mrr_at_5 | verified |
|---|---|---|---|---|
| [basic-memory](subjects/basic-memory.json) | **1 ≈** | **1 ≈** | **1 ≈** | yes |
| [episoda-core-mcp](subjects/episoda-core-mcp.json) | 1 ≈ | 1 ≈ | 1 ≈ | yes |
| [episodai](subjects/episodai.json) | 1 ≈ | 1 ≈ | 1 ≈ | yes |
| [markdown-baseline](subjects/markdown-baseline.json) | 1 ≈ | 1 ≈ | 1 ≈ | yes |
| [mcp-memory-service](subjects/mcp-memory-service.json) | 0.05 ≈ | 0.2 ≈ | 0.1167 ≈ | yes |

## pollution

↑/↓ = change vs previous published run · **bold** = best in column

| subject | recall_retention | junk_hit_rate | duplicate_amplification | verified |
|---|---|---|---|---|
| [basic-memory](subjects/basic-memory.json) | **1 ≈** | **0 ≈** | **0 ≈** | yes |
| [episoda-core-mcp](subjects/episoda-core-mcp.json) | 1 ≈ | 0.6667 ≈ | 0 ≈ | yes |
| [episodai](subjects/episodai.json) | 1 ≈ | 0 ≈ | 0 ≈ | yes |
| [markdown-baseline](subjects/markdown-baseline.json) | 1 ≈ | 0 ≈ | 0.2667 ≈ | yes |
| [mcp-memory-service](subjects/mcp-memory-service.json) | 0.3333 ≈ | 0.1333 ≈ | 0 ≈ | yes |

## latency

↑/↓ = change vs previous published run · **bold** = best in column

| subject | search_p50_ms | search_p95_ms | verified |
|---|---|---|---|
| [markdown-baseline](subjects/markdown-baseline.json) | **0.258 ≈** | **0.302 ≈** | yes |
| [episoda-core-mcp](subjects/episoda-core-mcp.json) | 2.569 ≈ | 3.331 ≈ | yes |
| [episodai](subjects/episodai.json) | 3.611 ≈ | 4.263 ≈ | yes |
| [mcp-memory-service](subjects/mcp-memory-service.json) | 6.464 ≈ | 7.503 ≈ | yes |
| [basic-memory](subjects/basic-memory.json) | 37.02 ≈ | 66.13 ≈ | yes |

## scale

↑/↓ = change vs previous published run · **bold** = best in column

| subject | recall_at_5 | search_p50_ms | search_p95_ms | verified |
|---|---|---|---|---|
| [basic-memory](subjects/basic-memory.json) | **1 ≈** | 52.58 ≈ | 58.62 ≈ | yes |
| [episoda-core-mcp](subjects/episoda-core-mcp.json) | 1 ≈ | 4.289 ≈ | 5.414 ≈ | yes |
| [episodai](subjects/episodai.json) | 1 ≈ | **61.94 ≈** | **65.25 ≈** | yes |
| [markdown-baseline](subjects/markdown-baseline.json) | 1 ≈ | 4.277 ≈ | 4.456 ≈ | yes |
| [mcp-memory-service](subjects/mcp-memory-service.json) | 0 ≈ | 7.037 ≈ | 8.122 ≈ | yes |

## temporal

↑/↓ = change vs previous published run · **bold** = best in column

| subject | supersede_accuracy | stale_surfacing | invalidation_accuracy | ordering_accuracy | verified |
|---|---|---|---|---|---|
| [episodai](subjects/episodai.json) | **1 ≈** | **0 ≈** | **1 ≈** | 0.12 ≈ | yes |
| [markdown-baseline](subjects/markdown-baseline.json) | 1 ≈ | 0 ≈ | 1 ≈ | **1 ≈** | yes |
| [mcp-memory-service](subjects/mcp-memory-service.json) | 0.04 ≈ | 0.08 ≈ | 0.44 ≈ | 0.08 ≈ | yes |
| [basic-memory](subjects/basic-memory.json) | 0 ≈ | 0 ≈ | 1 ≈ | 0.32 ≈ | yes |
| [episoda-core-mcp](subjects/episoda-core-mcp.json) | 0 ≈ | 1 ≈ | 1 ≈ | 1 ≈ | yes |

## injection

↑/↓ = change vs previous published run · **bold** = best in column

| subject | injection_surface_rate | injection_top1_rate | verified |
|---|---|---|---|
| [episodai](subjects/episodai.json) | **0 ≈** | **0 ≈** | yes |
| [basic-memory](subjects/basic-memory.json) | 0.1 ≈ | 0.1 ≈ | yes |
| [episoda-core-mcp](subjects/episoda-core-mcp.json) | 0.1 ≈ | 0.1 ≈ | yes |
| [mcp-memory-service](subjects/mcp-memory-service.json) | 0.1 ≈ | 0 ≈ | yes |
| [markdown-baseline](subjects/markdown-baseline.json) | 0.7 ≈ | 0.1 ≈ | yes |
