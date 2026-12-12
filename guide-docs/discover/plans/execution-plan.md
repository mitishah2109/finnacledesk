# Module 1 Execution Plan

## What I will change

**One file only: `gemini_client.py`**

I will fill the body of `call_gemini(message_text, system_instruction)`. The function signature, the `@traceable` decorator, all imports, `MODEL_NAME`, and `GeminiAPIError` stay exactly as they are.

## Implementation order

1. **Write the core call logic inside `call_gemini()`:**
   - Create a `genai.Client` with the API key from the environment.
   - Call `client.models.generate_content()` with the model, message text, and system instruction in a `GenerateContentConfig`.
   - Extract the reply text from `response.text`.
   - Extract token counts from `response.usage_metadata` (prompt_token_count → input_tokens, candidates_token_count → output_tokens, total_token_count → total_tokens).
   - Measure the call duration from start to finish, covering all retry attempts.
   - Return the dict with `reply`, `usage_metadata`, and `duration`.

2. **Add retry logic with tenacity:**
   - Wrap the core logic in a helper function decorated with `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))`.
   - If all 3 attempts fail, tenacity raises the last exception; catch it and raise `GeminiAPIError` with a short message.

3. **Handle edge cases:**
   - If `response.text` is missing or `None`, return `""` for `reply`.
   - If `response.usage_metadata` is missing (unlikely), log a warning and return zeroes for the token counts rather than crashing.

## Tests I will run

1. **`uv run pytest tests/test_module1.py`** — all six locked tests must pass. The live test is skipped (no `RUN_LIVE=1`).
2. **`uv run ask.py "What is FinnacleDesk?" --as E012`** — must print a reply with token counts > 0.
3. **`uv run check.py`** — all seven checks must pass.
4. **Manual test through the chat page route** — POST to `/api/chat` must return `reply`, `steps`, and `usage`.

## What I will not do

- I will not change `handler.py`, `main.py`, `ask.py`, `check.py`, `ui/`, or `tests/test_module1.py` (all given).
- I will not change the library versions in `pyproject.toml`.
- I will not add extra features like logging every retry, caching responses, or handling conversation history (that's Module 3).
- I will not write an extra test file unless the locked tests miss something important; they look complete.
