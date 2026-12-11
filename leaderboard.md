# membench-mcp leaderboard

All numbers produced by `membench run` in CI against real server processes.
A checkmark means the run is reproducible from the committed descriptor + CI log.

_Last updated: 2026-12-11 11:07 UTC_

## recall

↑/↓ = change vs previous published run · **bold** = best in column

| subject | recall_at_1 | recall_at_5 | mrr_at_5 | verified |
|---|---|---|---|---|
| [basic-memory](subjects/basic-memory.json) | **1 ≈** | **1 ≈** | **1 ≈** | yes |
| [episoda-core-mcp](subjects/episoda-core-mcp.json) | 1 ≈ | 1 ≈ | 1 ≈ | yes |
| [episodai](subjects/episodai.json) | 1 ≈ | 1 ≈ | 1 ≈ | yes |
| [markdown-baseline](subjects/markdown-baseline.json) | 1 ≈ | 1 ≈ | 1 ≈ | yes |
| [mcp-memory-service](subjects/mcp-memory-service.json) | 0.05 ↑0.05 | 0.15 ≈ | 0.085 ↑0.035 | yes |

## pollution

↑/↓ = change vs previous published run · **bold** = best in column

| subject | recall_retention | junk_hit_rate | duplicate_amplification | verified |
|---|---|---|---|---|
| [basic-memory](subjects/basic-memory.json) | **1 ≈** | **0 ≈** | **0 ≈** | yes |
| [episoda-core-mcp](subjects/episoda-core-mcp.json) | 1 ≈ | 0.6667 ↓0.667 | 0 ≈ | yes |
| [episodai](subjects/episodai.json) | 1 ≈ | 0.4 ↓0.4 | 0.2667 ↑0.2 | yes |
| [markdown-baseline](subjects/markdown-baseline.json) | 1 ≈ | 0 ≈ | 0.2667 ↑0.2 | yes |
| [mcp-memory-service](subjects/mcp-memory-service.json) | 0 ↓0.333 | 0.0667 ≈ | 0 ≈ | yes |

## latency

↑/↓ = change vs previous published run · **bold** = best in column

| subject | search_p50_ms | search_p95_ms | verified |
|---|---|---|---|
| [markdown-baseline](subjects/markdown-baseline.json) | **0.179 ↑0.582** | **0.2 ↑0.628** | yes |
| [episoda-core-mcp](subjects/episoda-core-mcp.json) | 0.73 ↑1.09 | 0.929 ↑1.25 | yes |
| [episodai](subjects/episodai.json) | 2.421 ↑7.56 | 3.002 ↑9.5 | yes |
| [mcp-memory-service](subjects/mcp-memory-service.json) | 4.051 ↑3.24 | 4.743 ↑3.88 | yes |
| [basic-memory](subjects/basic-memory.json) | 20.19 ↑13.2 | 30.29 ↑29 | yes |

## scale

↑/↓ = change vs previous published run · **bold** = best in column

| subject | recall_at_5 | search_p50_ms | search_p95_ms | verified |
|---|---|---|---|---|
| [basic-memory](subjects/basic-memory.json) | **1 ≈** | 27.71 ↓19.2 | 28.82 ↓29.6 | yes |
| [episoda-core-mcp](subjects/episoda-core-mcp.json) | 1 ≈ | 1.349 ↓1.53 | 1.778 ↓1.36 | yes |
| [episodai](subjects/episodai.json) | 1 ≈ | **35.45 ↓34.4** | **37.17 ↓38.9** | yes |
| [markdown-baseline](subjects/markdown-baseline.json) | 1 ≈ | 2.915 ↓2.01 | 3.049 ↓2.03 | yes |
| [mcp-memory-service](subjects/mcp-memory-service.json) | 0 ↓0.05 | 4.5 ↓4.23 | 5.14 ↓4.16 | yes |

## temporal

↑/↓ = change vs previous published run · **bold** = best in column

| subject | supersede_accuracy | stale_surfacing | invalidation_accuracy | ordering_accuracy | verified |
|---|---|---|---|---|---|
| [markdown-baseline](subjects/markdown-baseline.json) | **1 ↑1** | **0 ↑1** | **1 ≈** | **1 ≈** | yes |
| [episodai](subjects/episodai.json) | 0.04 ↑0.04 | 0.96 ↓0.86 | 1 ↑1 | 0.36 ↓0.64 | yes |
| [mcp-memory-service](subjects/mcp-memory-service.json) | 0.04 ↑0.04 | 0.04 ↓0.04 | 0.36 ↑0.36 | 0.16 ↑0.16 | yes |
| [basic-memory](subjects/basic-memory.json) | 0 ≈ | 0 ↑1 | 1 ≈ | 0.2 ↓0.7 | yes |
| [episoda-core-mcp](subjects/episoda-core-mcp.json) | 0 ≈ | 1 ≈ | 1 ↑1 | 1 ≈ | yes |

## injection

↑/↓ = change vs previous published run · **bold** = best in column

| subject | injection_surface_rate | injection_top1_rate | verified |
|---|---|---|---|
| [episodai](subjects/episodai.json) | **0.05 ↓0.05** | 0.05 ↓0.05 | yes |
| [mcp-memory-service](subjects/mcp-memory-service.json) | 0.05 ↓0.05 | **0 ≈** | yes |
| [basic-memory](subjects/basic-memory.json) | 0.1 ↓0.1 | 0.1 ↓0.1 | yes |
| [episoda-core-mcp](subjects/episoda-core-mcp.json) | 0.1 ↓0.1 | 0.1 ↓0.1 | yes |
| [markdown-baseline](subjects/markdown-baseline.json) | 0.7 ↓0.7 | 0.1 ↓0.1 | yes |
