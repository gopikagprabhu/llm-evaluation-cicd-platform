from pathlib import Path

import pytest

from llm_eval.config import Settings
from llm_eval.datasets import Dataset, TestCase
from llm_eval.engine import RunResult, build_prompt, run_evaluation, save_run
from llm_eval.exceptions import ProviderError, ResultStorageError
from llm_eval.providers import LLMProvider, LLMResponse


class FakeProvider(LLMProvider):
    name = "ollama"

    def generate(self, prompt: str) -> LLMResponse:
        if "boom" in prompt:
            raise ProviderError("simulated failure")
        return LLMResponse("answer", self.name, "fake", 4, 2, "ollama_reported")


def make_dataset() -> Dataset:
    return Dataset(
        name="n",
        version="1",
        cases=(
            TestCase(id="a", question="boom", expected_answer="x"),
            TestCase(id="b", question="ok", expected_answer="secret-answer"),
        ),
    )


def run() -> RunResult:
    settings = Settings()
    return run_evaluation(make_dataset(), FakeProvider(settings), settings)


def test_one_failure_does_not_stop_the_run() -> None:
    result = run()
    assert [case.status for case in result.cases] == ["error", "completed"]
    assert (result.completed, result.errors) == (1, 1)
    assert result.cases[0].actual_answer is None


def test_prompt_has_context_but_not_expected_answer() -> None:
    case = TestCase(id="c", question="q", expected_answer="secret", context=("fact",))
    prompt = build_prompt(case)
    assert "fact" in prompt
    assert "secret" not in prompt


def test_saved_run_can_be_reloaded(tmp_path: Path) -> None:
    result = run()
    path = save_run(result, tmp_path / "results")
    assert RunResult.model_validate_json(path.read_text(encoding="utf-8")) == result


def test_save_failure(tmp_path: Path) -> None:
    blocker = tmp_path / "file"
    blocker.write_text("x", encoding="utf-8")
    with pytest.raises(ResultStorageError):
        save_run(run(), blocker)
