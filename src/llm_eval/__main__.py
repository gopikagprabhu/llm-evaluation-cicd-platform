
"""Entry point for `python -m llm_eval`."""

import argparse
import sys
from pathlib import Path

from llm_eval import __version__
from llm_eval.config import load_settings
from llm_eval.datasets import load_dataset
from llm_eval.engine import run_evaluation, save_run
from llm_eval.environment import is_ready, run_checks
from llm_eval.exceptions import LLMEvalError
from llm_eval.logging_config import configure_logging
from llm_eval.providers import create_provider


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="llm_eval")
    commands = parser.add_subparsers(dest="command")

    ask = commands.add_parser(
        "ask", help="send one prompt to the configured model"
    )
    ask.add_argument("prompt")

    run = commands.add_parser(
        "run", help="evaluate a dataset using the configured model"
    )
    run.add_argument("dataset", type=Path, help="path to a JSON or JSONL dataset")
    run.add_argument(
        "--output-dir",
        type=Path,
        default=Path("results"),
        help="directory for saved evaluation results (default: results)",
    )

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

    if args.command == "run":
        try:
            dataset = load_dataset(args.dataset)
            provider = create_provider(settings)

            result = run_evaluation(dataset, provider, settings)
            output_path = save_run(result, args.output_dir)

        except LLMEvalError as error:
            logger.error("Evaluation failed: %s", error)
            print(f"ERROR: {error}", file=sys.stderr)
            return 1

        print(f"Evaluation completed: {result.run_id}")
        print(f"Dataset: {result.dataset_name} (v{result.dataset_version})")
        print(f"Provider: {result.provider}")
        print(f"Requested model: {result.requested_model}")
        print(f"Total cases: {len(result.cases)}")
        print(f"Completed: {result.completed}")
        print(f"Errors: {result.errors}")
        print(f"Results saved to: {output_path}")

        return 0 if result.errors == 0 else 1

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
