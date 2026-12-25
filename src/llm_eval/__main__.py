"""Entry point for `python -m llm_eval`."""

import sys

from llm_eval import __version__
from llm_eval.config import load_settings
from llm_eval.environment import is_ready, run_checks
from llm_eval.exceptions import LLMEvalError
from llm_eval.logging_config import configure_logging


def main() -> int:
    """Run the environment check. Returns the process exit code."""
    try:
        settings = load_settings()
        logger = configure_logging(settings)
    except LLMEvalError as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 2

    logger.info("Starting version %s (env=%s)", __version__, settings.app_env)
    results = run_checks()
    print(f"LLM Evaluation Platform {__version__}")
    for result in results:
        print(f"[{result.status:<4}] {result.name}: {result.detail}")

    ready = is_ready(results)
    print("Environment ready." if ready else "Environment NOT ready.")
    logger.info("Environment check finished (ready=%s)", ready)
    return 0 if ready else 1


if __name__ == "__main__":
    raise SystemExit(main())
