import pytest

from llm_eval import environment
from llm_eval.environment import CheckResult, check_executable, check_python, is_ready


@pytest.mark.parametrize(
    ("version", "expected"), [((3, 12), True), ((3, 11), False), ((3, 13), False)]
)
def test_check_python(version: tuple[int, int], expected: bool) -> None:
    assert check_python(version).passed is expected


def test_missing_optional_program_is_a_warning(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(environment.shutil, "which", lambda name: None)
    result = check_executable("ollama", required=False)
    assert result.status == "WARN"
    assert is_ready([result])


def test_missing_required_program_fails() -> None:
    result = CheckResult(name="git", passed=False, required=True, detail="missing")
    assert result.status == "FAIL"
    assert not is_ready([result])
