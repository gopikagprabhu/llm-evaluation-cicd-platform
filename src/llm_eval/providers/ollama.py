"""Local models served by Ollama."""

from llm_eval.exceptions import ProviderError
from llm_eval.providers.base import LLMProvider, LLMResponse


class OllamaProvider(LLMProvider):
    name = "ollama"

    def generate(self, prompt: str) -> LLMResponse:
        settings = self.settings
        data = self._post(
            f"{settings.ollama_base_url.rstrip('/')}/api/chat",
            {
                "model": settings.ollama_model,
                "messages": [{"role": "user", "content": prompt}],
                "stream": False,
                "options": {
                    "temperature": settings.temperature,
                    "seed": settings.seed,
                    "num_predict": settings.max_tokens,
                },
            },
        )
        try:
            text = data["message"]["content"]
        except (KeyError, TypeError) as error:
            raise ProviderError("ollama response has no message content") from error
        input_tokens = data.get("prompt_eval_count")
        output_tokens = data.get("eval_count")
        complete = input_tokens is not None and output_tokens is not None
        return LLMResponse(
            text=text,
            provider=self.name,
            model=data.get("model", settings.ollama_model),
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            token_source="ollama_reported" if complete else "unavailable",
        )
