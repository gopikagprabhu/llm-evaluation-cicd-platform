"""Central logging setup: console output plus an optional rotating file."""

import logging
import sys
from logging.handlers import RotatingFileHandler

from llm_eval.config import Settings
from llm_eval.exceptions import ConfigurationError

LOGGER_NAME = "llm_eval"
LOG_FORMAT = "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s"


def reset_logging() -> None:
    """Close and remove all handlers on the platform logger.

    Closing matters on Windows, where an open log file cannot be deleted.
    """
    logger = logging.getLogger(LOGGER_NAME)
    for handler in list(logger.handlers):
        logger.removeHandler(handler)
        handler.close()


def configure_logging(settings: Settings) -> logging.Logger:
    """Configure and return the platform logger. Safe to call repeatedly."""
    reset_logging()
    logger = logging.getLogger(LOGGER_NAME)
    logger.setLevel(settings.log_level)
    logger.propagate = False

    handlers: list[logging.Handler] = [logging.StreamHandler(sys.stderr)]
    if settings.log_to_file:
        try:
            settings.log_dir.mkdir(parents=True, exist_ok=True)
            handlers.append(
                RotatingFileHandler(
                    settings.log_dir / "llm_eval.log",
                    maxBytes=1_000_000,
                    backupCount=3,
                    encoding="utf-8",
                )
            )
        except OSError as error:
            raise ConfigurationError(
                f"Cannot write logs to '{settings.log_dir}': {error}"
            ) from error

    formatter = logging.Formatter(LOG_FORMAT)
    for handler in handlers:
        handler.setFormatter(formatter)
        logger.addHandler(handler)
    return logger
