"""Read datasets from `.json` or `.jsonl` files."""
import json
from pathlib import Path

from pydantic import ValidationError
from llm_eval.datasets.models import Dataset
from llm_eval.exceptions import DatasetError


def load_dataset(path: Path) -> Dataset:
    """Load and validate a dataset.

    JSON holds the whole dataset object. JSONL holds one test case per line;
    the file name becomes the dataset name and the version is "unversioned".
    """
    suffix = path.suffix.lower()
    if suffix not in {".json", ".jsonl"}:
        raise DatasetError(f"Unsupported file type '{suffix}': use .json or .jsonl")
    try:
        text = path.read_text(encoding="utf-8-sig")
        if suffix == ".json":
            data = json.loads(text)
        else:
            data = {
                "name": path.stem,
                "version": "unversioned",
                "cases": [json.loads(line) for line in text.splitlines() if line.strip()],
            }
        return Dataset.model_validate(data)
    except OSError as error:
        raise DatasetError(f"Cannot read dataset '{path}': {error}") from error
    except (json.JSONDecodeError, UnicodeDecodeError) as error:
        raise DatasetError(f"'{path}' is not valid UTF-8 JSON: {error}") from error
    except ValidationError as error:
        raise DatasetError(f"Invalid dataset '{path}': {error}") from error
