from pathlib import Path

import pytest

from llm_eval.config import Settings
from llm_eval.exceptions import ConfigurationError
from llm_eval.logging_config import configure_logging


def test_writes_log_file(tmp_path: Path) -> None:
    logger = configure_logging(Settings(log_dir=tmp_path / "out"))
    logger.info("hello")
    text = (tmp_path / "out" / "llm_eval.log").read_text(encoding="utf-8")
    assert "hello" in text


def test_repeated_setup_does_not_duplicate_handlers() -> None:
    configure_logging(Settings(log_to_file=False))
    logger = configure_logging(Settings(log_to_file=False))
    assert len(logger.handlers) == 1


def test_unusable_log_directory(tmp_path: Path) -> None:
    blocker = tmp_path / "a_file"
    blocker.write_text("x", encoding="utf-8")
    with pytest.raises(ConfigurationError):
        configure_logging(Settings(log_dir=blocker))
