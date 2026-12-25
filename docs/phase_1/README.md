# Phase 1: Architecture and environment

## Overview and objectives
Create a clean, testable foundation: package layout, validated settings,
logging, an environment check, tests and Git setup.

## Technical concepts
- **Virtual environment:** a private set of packages for this project.
- **Environment variable:** a setting supplied from outside the code.
- **Editable install (`pip install -e .`):** Python imports your source
  directly, so edits apply without reinstalling.
- **Exit code:** a number a program returns; 0 means success. CI uses it to
  pass or fail a job.

## Workflow
`python -m llm_eval` -> load settings -> configure logging -> run checks ->
print report -> exit code (0 ready, 1 not ready, 2 bad configuration).

## Design decisions
See `../technical_decisions.md`. Ollama is only a warning now because nothing
calls it until Phase 2.

## Modules (`src/llm_eval/`)
| Module | Purpose |
|---|---|
| `config.py` | Typed settings from environment and `.env` |
| `logging_config.py` | Console (stderr) and rotating file logs |
| `environment.py` | Python, Git and Ollama checks |
| `exceptions.py` | Shared error types |
| `__main__.py` | Command entry point |

## Dependencies
pydantic 2.12.5, pydantic-settings 2.12.0, pytest 9.0.2 (development).

## Implementation steps
1. Create and activate `.venv`.
2. Install requirements and the package.
3. Copy `.env.example` to `.env`.
4. Run the environment check and tests.
5. Commit and push.

## Expected output
Three check lines (`python`, `git`, `ollama`), then `Environment ready.` A log
file appears at `logs/llm_eval.log`.

## Known limitations
- Checks only that Git and Ollama are on PATH, not that they work.
- No model calls yet.
- `.env` and `logs/` are resolved from the current folder: run from the
  project root.
- Transitive dependencies are not locked.
