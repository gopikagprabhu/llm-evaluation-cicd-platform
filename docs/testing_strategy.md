# Testing strategy

- **Unit tests** (`tests/unit`): one module, no network, no real services.
- **Integration tests** (`tests/integration`, marker `integration`): real
  processes or services.
- Tests never read your real `.env` or `LLM_EVAL_*` variables.
- Later phases use fake LLM providers so CI does not need a running model.

```powershell
pytest -v                        # everything
pytest -m "not integration" -v   # unit tests only
```
