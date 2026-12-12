# Module 1 Requirements — The Gemini Call

## Goal
Fill in `call_gemini(message_text, system_instruction)` in `gemini_client.py` so FinnacleDesk can send each employee question to Gemini and show the answer with the real token counts Gemini charged for.

## Functional Requirements

**FR1. Send the question and system instruction to Gemini**  
`call_gemini()` creates a `genai.Client` using the API key from the `GEMINI_API_KEY` environment variable, then calls `client.models.generate_content(model=MODEL_NAME, contents=message_text, config=types.GenerateContentConfig(system_instruction=system_instruction))`.

**FR2. Return the reply, real token counts, and call duration**  
The function returns a dict with three keys:
- `reply`: the text from the response (empty string `""` if no text)
- `usage_metadata`: a dict with `input_tokens`, `output_tokens`, `total_tokens`, read from the response's `usage_metadata` fields (`prompt_token_count`, `candidates_token_count`, `total_token_count`)
- `duration`: the wall-clock seconds the call took, covering all retry attempts

**FR3. Retry on failure, up to 3 attempts total**  
If the call raises any exception, the function waits a bit and tries again. It allows at most 3 attempts in all, with an exponential backoff: wait 1 second before the second attempt, then up to 4 seconds before the third. This is done with tenacity's `@retry` decorator: `stop_after_attempt(3)` and `wait_exponential(multiplier=1, min=1, max=4)`.

**FR4. Raise `GeminiAPIError` after all retries fail**  
If all 3 attempts fail, raise `GeminiAPIError` with a short message like "Gemini unavailable after 3 attempts". The handler catches this and shows the employee a friendly message.

## Guardrails

**G1. The API key never leaves the environment**  
The key is read from `os.getenv("GEMINI_API_KEY")` and passed to the client. It is never logged, printed, or written into any file. The finish check will scan staged files to prove no key leaked.

**G2. Token counts are always real, never estimated**  
The counts come directly from `response.usage_metadata`. If that field is missing (unexpected, but possible), the function logs a warning and returns zeroes rather than guessing. LangSmith's cost depends on these numbers, so accuracy matters.

**G3. Existing code and library versions stay as given**  
The `@traceable` decorator, all imports, `MODEL_NAME`, `GeminiAPIError`, and `pyproject.toml` versions remain unchanged. Only the body of `call_gemini()` is written.

## Testing

**T1. Locked tests in `tests/test_module1.py` all pass**  
Six tests with a fake Gemini client verify: the reply is returned, token counts are real (from usage_metadata), the model/contents/config are sent correctly, duration ≥ 0, one failure is retried, and three failures raise `GeminiAPIError` after exactly 3 attempts.

**T2. `uv run ask.py "What is FinnacleDesk?" --as E012` prints a reply with real token counts > 0**  
This calls the live Gemini API (requires a valid key in `.env`). The printed JSON must have `"usage"` with `"input_tokens"`, `"output_tokens"`, `"total_tokens"` all greater than zero.

**T3. `uv run check.py` passes every line**  
The check script runs seven checks: `.env` settings, chat page GET, employees endpoint, chat endpoint POST, Gemini API, LangSmith tracing, and handler function. All must report PASS.

**T4. No API key in staged files**  
The command `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` finds nothing (exit code 1 from grep, meaning no match). This proves G1.
