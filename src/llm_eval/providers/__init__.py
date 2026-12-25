"""Language model providers."""

from llm_eval.config import Settings
from llm_eval.exceptions import ConfigurationError
from llm_eval.providers.base import LLMProvider, LLMResponse
from llm_eval.providers.ollama import OllamaProvider
from llm_eval.providers.openai import OpenAIProvider

__all__ = ["LLMProvider", "LLMResponse", "create_provider"]


def create_provider(settings: Settings) -> LLMProvider:
    """Build the provider selected in the settings."""
    if settings.provider == "ollama":
        return OllamaProvider(settings)
    if not settings.openai_model or not (
        settings.openai_api_key and settings.openai_api_key.get_secret_value()
    ):
        raise ConfigurationError(
            "OpenAI needs LLM_EVAL_OPENAI_MODEL and LLM_EVAL_OPENAI_API_KEY"
        )
    return OpenAIProvider(settings)
