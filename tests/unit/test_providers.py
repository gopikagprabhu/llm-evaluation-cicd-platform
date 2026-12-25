"""Provider tests using a fake HTTP transport (no model or network needed)."""

import json

import httpx
import pytest

from llm_eval.config import Settings
from llm_eval.exceptions import ConfigurationError, ProviderError
from llm_eval.providers import create_provider
from llm_eval.providers.ollama import OllamaProvider
from llm_eval.providers.openai import OpenAIProvider


def client_for(handler) -> httpx.Client:
    return httpx.Client(transport=httpx.MockTransport(handler))


def test_ollama_success() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.path == "/api/chat"
        assert json.loads(request.content)["stream"] is False
        return httpx.Response(
            200,
            json={"message": {"content": "hi"}, "prompt_eval_count": 3, "eval_count": 1},
        )

    result = OllamaProvider(Settings(), client_for(handler)).generate("hello")
    assert (result.text, result.input_tokens, result.output_tokens) == ("hi", 3, 1)
    assert result.token_source == "ollama_reported"


def test_missing_counts_are_not_invented() -> None:
    handler = lambda request: httpx.Response(200, json={"message": {"content": "x"}})
    result = OllamaProvider(Settings(), client_for(handler)).generate("p")
    assert result.input_tokens is None
    assert result.token_source == "unavailable"


@pytest.mark.parametrize(
    "response",
    [
        httpx.Response(404, text="model not found"),
        httpx.Response(200, text="not json"),
        httpx.Response(200, json={}),
    ],
)
def test_bad_responses(response: httpx.Response) -> None:
    provider = OllamaProvider(Settings(), client_for(lambda request: response))
    with pytest.raises(ProviderError):
        provider.generate("p")


def test_connection_failure() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        raise httpx.ConnectError("refused", request=request)

    with pytest.raises(ProviderError, match="Cannot reach"):
        OllamaProvider(Settings(), client_for(handler)).generate("p")


def test_openai_success() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.headers["Authorization"] == "Bearer test-key"
        return httpx.Response(
            200,
            json={
                "choices": [{"message": {"content": "yo"}}],
                "usage": {"prompt_tokens": 5, "completion_tokens": 2},
            },
        )

    settings = Settings(openai_model="some-model", openai_api_key="test-key")
    result = OpenAIProvider(settings, client_for(handler)).generate("p")
    assert result.token_source == "openai_reported"


def test_openai_requires_key_and_model() -> None:
    with pytest.raises(ConfigurationError):
        create_provider(Settings(provider="openai"))
