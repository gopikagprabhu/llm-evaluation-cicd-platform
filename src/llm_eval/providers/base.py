"""Common interface so the rest of the platform ignores provider differences."""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any, Literal

import httpx

from llm_eval.config import Settings
from llm_eval.exceptions import ProviderError

TokenSource = Literal["ollama_reported", "openai_reported", "unavailable"]


@dataclass(frozen=True)
class LLMResponse:
    """One model answer. Token counts are None when the server omits them."""

    text: str
    provider: str
    model: str
    input_tokens: int | None
    output_tokens: int | None
    token_source: TokenSource


class LLMProvider(ABC):
    """Base class for all providers."""

    name: str

    def __init__(self, settings: Settings, client: httpx.Client | None = None) -> None:
        self.settings = settings
        self._client = client or httpx.Client(timeout=settings.request_timeout)

    @abstractmethod
    def generate(self, prompt: str) -> LLMResponse:
        """Return the model's answer to a prompt."""

    def _post(
        self, url: str, payload: dict[str, Any], headers: dict[str, str] | None = None
    ) -> dict[str, Any]:
        """POST JSON and convert every transport problem into ProviderError."""
        try:
            response = self._client.post(url, json=payload, headers=headers)
            response.raise_for_status()
            data = response.json()
        except httpx.HTTPStatusError as error:
            raise ProviderError(
                f"{self.name} returned HTTP {error.response.status_code}: "
                f"{error.response.text[:200]}"
            ) from error
        except httpx.HTTPError as error:
            raise ProviderError(f"Cannot reach {self.name} at {url}: {error}") from error
        except ValueError as error:
            raise ProviderError(f"{self.name} returned invalid JSON") from error
        if not isinstance(data, dict):
            raise ProviderError(f"{self.name} returned an unexpected response")
        return data
