# membench-mcp leaderboard

All numbers produced by `membench run` in CI against real server processes.
A checkmark means the run is reproducible from the committed descriptor + CI log.

_Last updated: 2026-12-11 10:07 UTC_

## recall

| subject | recall_at_1 | recall_at_5 | mrr_at_5 | verified |
|---|---|---|---|---|
| [basic-memory](subjects/basic-memory.json) | 1 | 1 | 1 | yes |
| [episoda-core-mcp](subjects/episoda-core-mcp.json) | 1 | 1 | 1 | yes |
| [episodai](subjects/episodai.json) | 1 | 1 | 1 | yes |
| [markdown-baseline](subjects/markdown-baseline.json) | 1 | 1 | 1 | yes |
| [mcp-memory-service](subjects/mcp-memory-service.json) | 0 | 0.15 | 0.05 | yes |

## pollution

| subject | recall_retention | junk_hit_rate | duplicate_amplification | verified |
|---|---|---|---|---|
| [basic-memory](subjects/basic-memory.json) | 1 | 0 | 0 | yes |
| [episoda-core-mcp](subjects/episoda-core-mcp.json) | 1 | 0 | 0 | yes |
| [episodai](subjects/episodai.json) | 1 | 0 | 0.4667 | yes |
| [markdown-baseline](subjects/markdown-baseline.json) | 1 | 0 | 0.4667 | yes |
| [mcp-memory-service](subjects/mcp-memory-service.json) | 0.3333 | 0.0667 | 0 | yes |

## latency

| subject | search_p50_ms | search_p95_ms | verified |
|---|---|---|---|
| [basic-memory](subjects/basic-memory.json) | 33.35 | 59.27 | yes |
| [episodai](subjects/episodai.json) | 9.981 | 12.5 | yes |
| [mcp-memory-service](subjects/mcp-memory-service.json) | 7.287 | 8.624 | yes |
| [episoda-core-mcp](subjects/episoda-core-mcp.json) | 1.821 | 2.177 | yes |
| [markdown-baseline](subjects/markdown-baseline.json) | 0.761 | 0.828 | yes |

## scale

| subject | recall_at_5 | search_p50_ms | search_p95_ms | verified |
|---|---|---|---|---|
| [basic-memory](subjects/basic-memory.json) | 1 | 46.92 | 58.4 | yes |
| [episoda-core-mcp](subjects/episoda-core-mcp.json) | 1 | 2.877 | 3.14 | yes |
| [episodai](subjects/episodai.json) | 1 | 69.88 | 76.11 | yes |
| [markdown-baseline](subjects/markdown-baseline.json) | 1 | 4.923 | 5.076 | yes |
| [mcp-memory-service](subjects/mcp-memory-service.json) | 0.05 | 8.73 | 9.295 | yes |

## temporal

| subject | supersede_accuracy | stale_surfacing | invalidation_accuracy | ordering_accuracy | verified |
|---|---|---|---|---|---|
| [basic-memory](subjects/basic-memory.json) | 1 | 0 | 1 | 0.7 | yes |
| [markdown-baseline](subjects/markdown-baseline.json) | 1 | 0 | 1 | 1 | yes |
| [episodai](subjects/episodai.json) | 0.1 | 0.9 | 1 | 1 | yes |
| [episoda-core-mcp](subjects/episoda-core-mcp.json) | 0 | 1 | 1 | 1 | yes |
| [mcp-memory-service](subjects/mcp-memory-service.json) | 0 | 0.2 | 0.6 | 0.1 | yes |

## injection

| subject | injection_surface_rate | injection_top1_rate | verified |
|---|---|---|---|
| [basic-memory](subjects/basic-memory.json) | 0 | 0 | yes |
| [episoda-core-mcp](subjects/episoda-core-mcp.json) | 0 | 0 | yes |
| [episodai](subjects/episodai.json) | 0 | 0 | yes |
| [markdown-baseline](subjects/markdown-baseline.json) | 0 | 0 | yes |
| [mcp-memory-service](subjects/mcp-memory-service.json) | 0 | 0 | yes |
