# Operational Evidence

## Method
1. Start server with `CACHE_ENABLED=false`, run `python scripts/loadtest.py`, record `/metrics`.
2. Restart with `CACHE_ENABLED=true`, run the same script, record `/metrics`.

## Results (replace with YOUR real numbers and add screenshots in docs/)
| Metric | Before (no cache) | After (cache) |
|---|---|---|
| avg_latency_ms | <fill> | <fill> |
| llm_calls | <fill> | <fill> |
| est_cost_usd | <fill> | <fill> |
| cache_hit_rate | 0 | <fill> |

## Diagnostics
- Health check: `/health`
- Logs: JSON lines with latency and category per request
- Failure mode: LLM unavailable → rule-based fallback keeps the API responding
