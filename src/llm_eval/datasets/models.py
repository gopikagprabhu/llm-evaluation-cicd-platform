"""Validated shapes of datasets and test cases."""

import hashlib
import json
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, model_validator

Text = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]


class TestCase(BaseModel):
    """One question with its reference answer."""

    __test__ = False  # stops pytest treating this class as a test
    model_config = ConfigDict(extra="forbid", frozen=True)

    id: Text
    question: Text
    expected_answer: Text
    context: tuple[Text, ...] = ()  # source passages, used for faithfulness
    category: Text = "general"
    tags: tuple[Text, ...] = ()


class Dataset(BaseModel):
    """A named, versioned collection of test cases."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    name: Text
    version: Text
    cases: tuple[TestCase, ...] = Field(min_length=1)

    @model_validator(mode="after")
    def _ids_are_unique(self) -> "Dataset":
        ids = [case.id for case in self.cases]
        duplicates = sorted({item for item in ids if ids.count(item) > 1})
        if duplicates:
            raise ValueError(f"duplicate case ids: {', '.join(duplicates)}")
        return self

    @property
    def fingerprint(self) -> str:
        """Hash of the content, to prove two runs used the same data."""
        canonical = json.dumps(
            self.model_dump(mode="json"), sort_keys=True, ensure_ascii=False
        )
        return hashlib.sha256(canonical.encode("utf-8")).hexdigest()[:16]
