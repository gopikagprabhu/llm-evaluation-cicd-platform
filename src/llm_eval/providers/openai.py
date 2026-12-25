"""Optional OpenAI Chat Completions provider (billed by OpenAI)."""

from llm_eval.exceptions import ProviderError
from llm_eval.providers.base import LLMProvider, LLMResponse


class OpenAIProvider(LLMProvider):
    name = "openai"

    def generate(self, prompt: str) -> LLMResponse:
        settings = self.settings
        key = settings.openai_api_key.get_secret_value() if settings.openai_api_key else ""
        data = self._post(
            f"{settings.openai_base_url.rstrip('/')}/chat/completions",
            {
                "model": settings.openai_model,
                "messages": [{"role": "user", "content": prompt}],
                "temperature": settings.temperature,
                "seed": settings.seed,
                "max_completion_tokens": settings.max_tokens,
            },
            headers={"Authorization": f"Bearer {key}"},
        )
        try:
            text = data["choices"][0]["message"]["content"] or ""
        except (KeyError, IndexError, TypeError) as error:
            raise ProviderError("openai response has no message content") from error
        usage = data.get("usage") or {}
        input_tokens = usage.get("prompt_tokens")
        output_tokens = usage.get("completion_tokens")
        complete = input_tokens is not None and output_tokens is not None
        return LLMResponse(
            text=text,
            provider=self.name,
            model=data.get("model", settings.openai_model),
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            token_source="openai_reported" if complete else "unavailable",
        )
