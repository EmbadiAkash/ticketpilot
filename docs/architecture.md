# Architecture

```mermaid
flowchart LR
  U[Client / Support Portal] -->|POST /triage| API[FastAPI service]
  API --> C{Cache hit?}
  C -- yes --> R[Return cached result]
  C -- no --> A1[Agent 1: Classifier]
  A1 --> A2[Agent 2: Prioritizer]
  A2 --> A3[Agent 3: Responder]
  A3 --> LLM[(LLM API)]
  A1 --> LLM
  A3 --> R
  API --> M[/metrics + structured logs/]
  GH[GitHub Actions CI] --> IMG[Docker image] --> INF[Infriqa deployment]
  INF --> API
```

| Layer | Component | Purpose |
|---|---|---|
| Agents | Classifier, Prioritizer, Responder | Split the task into small, testable steps |
| API | FastAPI `/triage`, `/health`, `/metrics` | Serving and observability |
| Data | In-memory cache keyed by ticket hash | Cuts repeat LLM calls (cost + latency) |
| Infra | Docker + GitHub Actions + Infriqa | Repeatable build and deploy |
