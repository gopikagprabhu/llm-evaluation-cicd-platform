"""Run the real command in a new Python process."""

import os
import subprocess
import sys
from pathlib import Path

import pytest

pytestmark = pytest.mark.integration


def run_cli(cwd: Path, **env: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-m", "llm_eval"],
        cwd=cwd,
        env={**os.environ, **env},
        capture_output=True,
        text=True,
        timeout=30,
        check=False,
    )


def test_cli_reports_environment(tmp_path: Path) -> None:
    result = run_cli(tmp_path)
    assert result.returncode in (0, 1), result.stderr
    assert "python" in result.stdout
    assert (tmp_path / "logs" / "llm_eval.log").exists()


def test_cli_rejects_bad_configuration(tmp_path: Path) -> None:
    result = run_cli(tmp_path, LLM_EVAL_LOG_LEVEL="LOUD")
    assert result.returncode == 2
    assert "Invalid configuration" in result.stderr
