"""Application settings loaded from environment variables and `.env`."""

from pathlib import Path
from typing import Literal

from pydantic import ValidationError, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

from llm_eval.exceptions import ConfigurationError

LogLevel = Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]


class Settings(BaseSettings):
    """Validated platform settings.

    Priority, highest first: constructor arguments, environment variables,
    the `.env` file in the current directory, then the defaults below.
    """

    model_config = SettingsConfigDict(
        env_prefix="LLM_EVAL_",
        env_file=".env",
        env_file_encoding="utf-8-sig",  # tolerates the BOM some Windows tools add
        extra="ignore",
    )

    app_env: Literal["development", "test", "production"] = "development"
    log_level: LogLevel = "INFO"
    log_to_file: bool = True
    log_dir: Path = Path("logs")

    @field_validator("log_level", mode="before")
    @classmethod
    def _uppercase_log_level(cls, value: object) -> object:
        return value.upper() if isinstance(value, str) else value


def load_settings() -> Settings:
    """Load settings, converting validation failures into a readable error."""
    try:
        return Settings()
    except ValidationError as error:
        problems = "; ".join(
            f"LLM_EVAL_{str(item['loc'][0]).upper()}: {item['msg']}"
            for item in error.errors()
        )
        raise ConfigurationError(f"Invalid configuration: {problems}") from error
