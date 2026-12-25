# Phase 2: LLM providers

## Overview and objectives
Call a model through one interface, using local Ollama by default and OpenAI
optionally.

## Concepts and workflow
A **provider** hides the details of one model service.
`settings -> create_provider() -> generate(prompt) -> LLMResponse`

## Design decisions
- Plain `httpx` calls; no vendor SDKs.
- Temperature 0 and a fixed seed reduce variation. They do not guarantee
  identical answers.
- Token counts come only from the server. Missing counts stay `None`; nothing
  is estimated here. `token_source` records who reported them.

## Modules
`providers/base.py`, `ollama.py`, `openai.py`, `__init__.py` (factory).

## Dependencies
Adds httpx 0.28.1.

## Implementation steps
Update dependencies, set the model in `.env`, run the tests, then `ask`.

## Expected output
`python -m llm_eval ask "Say hello"` prints the answer and a token summary.

## Known limitations
- No retries or streaming.
- Some OpenAI models reject `temperature`, `seed` or other parameters.
- Ollama may omit the input token count when a prompt is cached.
