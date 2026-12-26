"""Save runs as JSON files."""

from pathlib import Path

from llm_eval.engine.models import RunResult
from llm_eval.exceptions import ResultStorageError


def save_run(result: RunResult, output_dir: Path) -> Path:
    """Write `<run_id>.json` and return its path."""
    path = output_dir / f"{result.run_id}.json"
    try:
        output_dir.mkdir(parents=True, exist_ok=True)
        path.write_text(result.model_dump_json(indent=2), encoding="utf-8")
    except OSError as error:
        raise ResultStorageError(f"Cannot save results to '{path}': {error}") from error
    return path
