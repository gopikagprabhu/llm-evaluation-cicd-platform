# Technical decisions

| # | Decision | Reason |
|---|---|---|
| 1 | `src/` layout | Tests import the installed package, which catches packaging mistakes early. |
| 2 | pydantic-settings | Typed, validated settings from environment variables; suits local use, CI and Docker. |
| 3 | Standard `logging` | No extra dependency; rotating file limits disk use. |
| 4 | `venv` + pinned requirements | Simple and reproducible. Direct dependencies are pinned; transitive ones are not yet locked. |
| 5 | Add dependencies only in the phase that uses them | Faster installs and fewer conflicts. |
| 6 | Python 3.12 only | Matches the development machine and keeps CI predictable. |
| 7 | LF line endings via `.gitattributes` | Same files on Windows and Linux CI. |

## Planned choices (not installed yet)
- FastAPI: typed API with automatic documentation.
- Ollama: free local inference. OpenAI stays optional.
- DeepEval: LLM metrics. Its compatibility with our pins is checked in Phase 5.
- PostgreSQL + SQLAlchemy: queryable evaluation history.
- Streamlit: dashboard written in Python.
