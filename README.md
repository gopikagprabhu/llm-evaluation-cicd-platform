<<<<<<< HEAD
# LLM Evaluation CI/CD Platform

Automated LLM testing, regression detection, latency and token cost tracking,
and deployment quality gates.

**Status:** Phase 1 of 14 (foundation). See `docs/development_progress.md`.

## Quick start (Windows PowerShell)

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements-dev.txt
pip install --no-deps -e .
Copy-Item .env.example .env
python -m llm_eval
pytest -v
```

## Documentation

- [Architecture](docs/architecture.md)
- [Technical decisions](docs/technical_decisions.md)
- [Testing strategy](docs/testing_strategy.md)
- [Progress](docs/development_progress.md)
- [Phase 1](docs/phase_1/README.md)
=======
# llm-evaluation-cicd-platform
Automated LLM evaluation, regression detection, performance monitoring and CI/CD deployment quality checks.
>>>>>>> 9117ed695293df00c719bf3a970ed7b26a2083f8
