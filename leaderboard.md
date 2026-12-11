# membench-mcp leaderboard

All numbers produced by `membench run` in CI against real server processes.
A checkmark means the run is reproducible from the committed descriptor + CI log.

_Last updated: 2026-12-11 09:36 UTC_

## recall

| subject | recall_at_1 | recall_at_5 | mrr_at_5 | verified |
|---|---|---|---|---|
| [basic-memory](subjects/basic-memory.json) | 1 | 1 | 1 | yes |
| [episoda-core-mcp](subjects/episoda-core-mcp.json) | 1 | 1 | 1 | yes |
| [episodai](subjects/episodai.json) | 1 | 1 | 1 | yes |
| [markdown-baseline](subjects/markdown-baseline.json) | 1 | 1 | 1 | yes |

## pollution

| subject | recall_retention | junk_hit_rate | duplicate_amplification | verified |
|---|---|---|---|---|
| [basic-memory](subjects/basic-memory.json) | 1 | 0 | 0 | yes |
| [episoda-core-mcp](subjects/episoda-core-mcp.json) | 1 | 0 | 0 | yes |
| [episodai](subjects/episodai.json) | 1 | 0 | 0.4667 | yes |
| [markdown-baseline](subjects/markdown-baseline.json) | 1 | 0 | 0.4667 | yes |

## latency

| subject | search_p50_ms | search_p95_ms | verified |
|---|---|---|---|
| [basic-memory](subjects/basic-memory.json) | 28.59 | 63.36 | yes |
| [episodai](subjects/episodai.json) | 9.578 | 11.76 | yes |
| [episoda-core-mcp](subjects/episoda-core-mcp.json) | 1.939 | 2.251 | yes |
| [markdown-baseline](subjects/markdown-baseline.json) | 0.748 | 0.801 | yes |
