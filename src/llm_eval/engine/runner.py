"""Run every test case through a provider."""

import logging
import uuid
from datetime import UTC, datetime

from llm_eval.config import Settings
from llm_eval.datasets import Dataset, TestCase
from llm_eval.engine.models import CaseResult, RunResult
from llm_eval.exceptions import ProviderError
from llm_eval.providers import LLMProvider

PROMPT_VERSION = "1"  # change whenever build_prompt changes

logger = logging.getLogger("llm_eval.engine")


def build_prompt(case: TestCase) -> str:
    """Create the model input. The expected answer is never included."""
    if not case.context:
        return f"Answer concisely.\n\nQuestion: {case.question}"
    passages = "\n".join(f"- {passage}" for passage in case.context)
    return (
        "Answer concisely using only the context.\n\n"
        f"Context:\n{passages}\n\nQuestion: {case.question}"
    )


def _run_case(case: TestCase, provider: LLMProvider) -> CaseResult:
    fields = {
        "case_id": case.id,
        "category": case.category,
        "question": case.question,
        "expected_answer": case.expected_answer,
        "context": case.context,
    }
    try:
        response = provider.generate(build_prompt(case))
    except ProviderError as error:
        logger.error("Case %s failed: %s", case.id, error)
        return CaseResult(**fields, status="error", error=str(error))
    return CaseResult(
        **fields,
        status="completed",
        actual_answer=response.text,
        model=response.model,
        input_tokens=response.input_tokens,
        output_tokens=response.output_tokens,
        token_source=response.token_source,
    )


def run_evaluation(
    dataset: Dataset, provider: LLMProvider, settings: Settings
) -> RunResult:
    """Run cases in order. One failed case does not stop the others."""
    started = datetime.now(UTC)
    results = []
    for number, case in enumerate(dataset.cases, start=1):
        logger.info("Case %d/%d: %s", number, len(dataset.cases), case.id)
        results.append(_run_case(case, provider))
    model = (
        settings.ollama_model if provider.name == "ollama" else settings.openai_model
    )
    return RunResult(
        run_id=f"{started:%Y%m%dT%H%M%SZ}-{uuid.uuid4().hex[:6]}",
        started_at=started,
        finished_at=datetime.now(UTC),
        dataset_name=dataset.name,
        dataset_version=dataset.version,
        dataset_fingerprint=dataset.fingerprint,
        provider=provider.name,
        requested_model=model,
        temperature=settings.temperature,
        seed=settings.seed,
        max_tokens=settings.max_tokens,
        prompt_version=PROMPT_VERSION,
        cases=tuple(results),
    )
