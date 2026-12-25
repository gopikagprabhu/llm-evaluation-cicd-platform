"""Shared fixtures that isolate tests from your real settings."""

import os
from collections.abc import Iterator
from pathlib import Path

import pytest

from llm_eval.logging_config import reset_logging


@pytest.fixture(autouse=True)
def isolated_environment(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> Iterator[None]:
    """Hide LLM_EVAL_* variables and the project `.env`, then close log files."""
    for key in list(os.environ):
        if key.upper().startswith("LLM_EVAL_"):
            monkeypatch.delenv(key)
    monkeypatch.chdir(tmp_path)
    yield
    reset_logging()
