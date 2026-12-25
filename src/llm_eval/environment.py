"""Checks that the local machine is ready for development."""

import shutil
import sys
from dataclasses import dataclass

REQUIRED_PYTHON = (3, 12)


@dataclass(frozen=True)
class CheckResult:
    """Outcome of one environment check."""

    name: str
    passed: bool
    required: bool
    detail: str

    @property
    def status(self) -> str:
        if self.passed:
            return "OK"
        return "FAIL" if self.required else "WARN"


def check_python(version: tuple[int, int] | None = None) -> CheckResult:
    """Check that the interpreter is Python 3.12."""
    major, minor = version or (sys.version_info.major, sys.version_info.minor)
    return CheckResult(
        name="python",
        passed=(major, minor) == REQUIRED_PYTHON,
        required=True,
        detail=f"found {major}.{minor}, need 3.12",
    )


def check_executable(name: str, *, required: bool) -> CheckResult:
    """Check that a program can be found on PATH (it is not executed)."""
    location = shutil.which(name)
    return CheckResult(
        name=name,
        passed=location is not None,
        required=required,
        detail=location or "not found on PATH",
    )


def run_checks() -> list[CheckResult]:
    """Run all checks. Ollama is only a warning until Phase 2 needs it."""
    return [
        check_python(),
        check_executable("git", required=True),
        check_executable("ollama", required=False),
    ]


def is_ready(results: list[CheckResult]) -> bool:
    """Return True when every required check passed."""
    return all(result.passed for result in results if result.required)
