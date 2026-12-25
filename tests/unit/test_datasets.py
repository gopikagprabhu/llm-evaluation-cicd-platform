import json
from pathlib import Path

import pytest

from llm_eval.datasets import load_dataset
from llm_eval.exceptions import DatasetError

SAMPLE = Path(__file__).parents[2] / "data" / "datasets" / "sample_qa.json"
CASE = {"id": "a", "question": "q", "expected_answer": "x"}


def write(path: Path, cases: list[dict]) -> Path:
    path.write_text(
        json.dumps({"name": "n", "version": "1", "cases": cases}), encoding="utf-8"
    )
    return path


def test_sample_dataset_is_valid() -> None:
    assert len(load_dataset(SAMPLE).cases) == 6


def test_fingerprint_changes_with_content(tmp_path: Path) -> None:
    first = load_dataset(write(tmp_path / "a.json", [CASE]))
    second = load_dataset(write(tmp_path / "b.json", [{**CASE, "question": "other"}]))
    assert first.fingerprint != second.fingerprint


def test_jsonl(tmp_path: Path) -> None:
    path = tmp_path / "cases.jsonl"
    path.write_text(json.dumps(CASE) + "\n\n", encoding="utf-8")
    assert load_dataset(path).name == "cases"


@pytest.mark.parametrize(
    "cases", [[], [CASE, CASE], [{**CASE, "question": "  "}], [{**CASE, "typo": 1}]]
)
def test_invalid_cases(tmp_path: Path, cases: list[dict]) -> None:
    with pytest.raises(DatasetError):
        load_dataset(write(tmp_path / "d.json", cases))


@pytest.mark.parametrize("name", ["missing.json", "data.csv"])
def test_unreadable(tmp_path: Path, name: str) -> None:
    with pytest.raises(DatasetError):
        load_dataset(tmp_path / name)
