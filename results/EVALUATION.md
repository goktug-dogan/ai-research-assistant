# Test and evaluation record

## Verified software testing

See `unit_test_results.txt` for the executed test log. Tests exercise the actual HTTP application with FastAPI TestClient and deterministic test doubles for external LLM calls. Test doubles do not measure LLM quality. JavaScript syntax is checked separately with `node --check static/app.js`.

## Live model benchmark — awaiting configuration

The user's local Ollama server is not reachable from this development environment. A local Ollama model does not require an API key. No actual LLM outputs or numerical improvements are claimed. Configure `.env` for a live model and run:

```bash
python -m tests.benchmark
```

Eight predefined scenarios generate 16 paired responses and 24 model requests with review enabled. Inspect raw responses and complete the review columns in the generated CSV.

| Metric | Baseline | Optimized |
| --- | --- | --- |
| Correctness (0–2 per case) | Pending | Pending |
| Groundedness (0–2 per case) | Pending | Pending |
| Completeness (0–2 per case) | Pending | Pending |
| Exact citation validation | Pending | Pending |
| Average latency | Pending | Pending |
| Average total tokens | Pending | Pending |

Review against `tests/scenarios.json` and original source passages. Report failures instead of replacing them with hypothetical values. Compare scores and discuss any tradeoff in latency and answer quality.
