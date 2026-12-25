"""Entry point for `python -m llm_eval`."""

import argparse
import sys

from llm_eval import __version__
from llm_eval.config import load_settings
from llm_eval.environment import is_ready, run_checks
from llm_eval.exceptions import LLMEvalError
from llm_eval.logging_config import configure_logging
from llm_eval.providers import create_provider


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="llm_eval")
    commands = parser.add_subparsers(dest="command")
    ask = commands.add_parser("ask", help="send one prompt to the configured model")
    ask.add_argument("prompt")
    return parser


def main(argv: list[str] | None = None) -> int:
    """Run a command. Without one, check the environment."""
    args = build_parser().parse_args(argv)
    try:
        settings = load_settings()
        logger = configure_logging(settings)
    except LLMEvalError as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 2

    logger.info("Starting version %s (env=%s)", __version__, settings.app_env)

    if args.command == "ask":
        try:
            response = create_provider(settings).generate(args.prompt)
        except LLMEvalError as error:
            logger.error("%s", error)
            return 1
        print(response.text)
        print(
            f"--- model={response.model} input_tokens={response.input_tokens} "
            f"output_tokens={response.output_tokens} source={response.token_source}"
        )
        return 0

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
