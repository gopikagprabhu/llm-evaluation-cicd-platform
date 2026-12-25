# Architecture

## Goal
Answer one question automatically on every change: **is this model or prompt
still good enough to release?**

## Target workflow (built over 14 phases)

```mermaid
flowchart LR
    D[Test dataset] --> E[Evaluation engine]
    P[LLM provider: Ollama / OpenAI] --> E
    E --> M[Metrics: quality, latency, tokens, cost]
    M --> R[Regression check vs baseline]
    R --> G[Quality gate: PASS / FAIL]
    M --> DB[(PostgreSQL)]
    DB --> API[FastAPI] --> UI[Streamlit]
    CI[GitHub Actions] --> E
    CI --> G
```

## Layers
| Layer | Responsibility | Phases |
|---|---|---|
| Core | settings, logging, errors | 1 |
| Providers | talk to language models | 2 |
| Domain | datasets, engine, metrics, cost, regression | 3-8 |
| Storage | evaluation history | 9 |
| Interfaces | API and dashboard | 10-11 |
| Delivery | CI, quality gates, containers | 12-14 |

**Dependency rule:** interfaces may use the domain; the domain never imports
FastAPI or Streamlit. This lets the CLI, API and CI share one engine.

## Current state (Phase 1)
`__main__` -> `config` -> `logging_config` -> `environment`
