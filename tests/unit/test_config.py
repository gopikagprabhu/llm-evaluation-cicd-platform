from pathlib import Path

import pytest

from llm_eval.config import load_settings
from llm_eval.exceptions import ConfigurationError


def test_defaults() -> None:
    settings = load_settings()
    assert settings.app_env == "development"
    assert settings.log_level == "INFO"
    assert settings.log_dir == Path("logs")


def test_environment_variable_overrides_env_file(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    (tmp_path / ".env").write_text("LLM_EVAL_LOG_LEVEL=ERROR\n", encoding="utf-8")
    assert load_settings().log_level == "ERROR"
    monkeypatch.setenv("LLM_EVAL_LOG_LEVEL", "debug")
    assert load_settings().log_level == "DEBUG"


def test_env_file_with_bom_is_read(tmp_path: Path) -> None:
    (tmp_path / ".env").write_text("LLM_EVAL_APP_ENV=test\n", encoding="utf-8-sig")
    assert load_settings().app_env == "test"


def test_invalid_value_raises_readable_error(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("LLM_EVAL_LOG_LEVEL", "LOUD")
    with pytest.raises(ConfigurationError, match="LLM_EVAL_LOG_LEVEL"):
        load_settings()
