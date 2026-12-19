# TicketPilot: AI Support Triage (Infriqa Design. Build. Operate. Challenge)

## Problem
Support teams lose hours manually sorting tickets. Urgent issues (double charges, outages) get buried.

## Solution
TicketPilot is a 3-agent pipeline (Classifier → Prioritizer → Responder) exposed as an API. It labels each ticket,
assigns P1/P2/P3 priority and drafts a reply. It uses an LLM when `ANTHROPIC_API_KEY` is set and falls back to
deterministic rules otherwise, so it never goes fully down.

## Design
See [docs/architecture.md](docs/architecture.md) for the diagram.

## Build
- Python 3.12, FastAPI, Pydantic
- Tests with pytest; CI builds and tests on every push (`.github/workflows/ci.yml`)
- Docker image for repeatable deploys

## Operate
- `GET /health` for liveness, `GET /metrics` for requests, cache hit rate, avg latency, LLM calls, estimated cost
- Structured JSON logs per request
- Optimisation: response cache. See [OPERATIONS.md](OPERATIONS.md) for before/after evidence
- Graceful degradation: rule-based mode when the LLM is unavailable

## Run locally (Windows PowerShell)
```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```
Open http://localhost:8000/docs and try `POST /triage`.

## Live deployment
URL: `<paste your Infriqa deployment URL here>`

## Tests
`pytest -q`
