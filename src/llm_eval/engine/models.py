"""Records produced by an evaluation run."""

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict


class CaseResult(BaseModel):
    """What happened for one test case. Scores are added in Phase 5."""

    model_config = ConfigDict(frozen=True)

    case_id: str
    category: str
    question: str
    expected_answer: str
    context: tuple[str, ...]
    status: Literal["completed", "error"]
    actual_answer: str | None = None
    error: str | None = None
    model: str | None = None
    input_tokens: int | None = None
    output_tokens: int | None = None
    token_source: str = "unavailable"


class RunResult(BaseModel):
    """One evaluation run, with what is needed to repeat it."""

    model_config = ConfigDict(frozen=True)

    run_id: str
    started_at: datetime
    finished_at: datetime
    dataset_name: str
    dataset_version: str
    dataset_fingerprint: str
    provider: str
    requested_model: str
    temperature: float
    seed: int
    max_tokens: int
    prompt_version: str
    cases: tuple[CaseResult, ...]

    @property
    def completed(self) -> int:
        return sum(case.status == "completed" for case in self.cases)

    @property
    def errors(self) -> int:
        return len(self.cases) - self.completed
