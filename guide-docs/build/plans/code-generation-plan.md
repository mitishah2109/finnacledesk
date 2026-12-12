# Module 1 — Code Generation Plan

This plan has checkboxes. I will tick each one in the same turn as I complete it.

---

## Step 1: Start the duration timer
- [x] At the very start of `call_gemini()`, before anything else, capture `start_time = time.time()`

**Why first?** The timer must start *before* the retry loop, so duration includes all attempts and all waits between them. If the timer starts inside the retried function, it resets at every attempt, which breaks the requirement.

---

## Step 2: Create the inner helper function that makes the actual API call
- [x] Inside `call_gemini()`, define a nested function `_do_call()` that:
  - Creates `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
  - Calls `client.models.generate_content(model=MODEL_NAME, contents=message_text, config=types.GenerateContentConfig(system_instruction=system_instruction))`
  - Returns the response object

**Why a helper?** The `@retry` decorator from tenacity needs to wrap a callable. This helper contains only the API call logic, not the timer.

---

## Step 3: Decorate the helper with tenacity's retry
- [x] Add `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))` above `_do_call()`

**What this does:** If `_do_call()` raises any exception, tenacity waits (1s, then up to 4s) and tries again, up to 3 times total. After 3 failures, tenacity re-raises the last exception.

---

## Step 4: Call the helper in a try/except and measure duration at the end
- [x] Call `response = _do_call()`
- [x] Catch all exceptions with `except Exception as e` and raise `GeminiAPIError(f"Gemini unavailable after 3 attempts: {e}")`
- [x] After successfully getting the response, measure duration: `duration = time.time() - start_time`

---

## Step 5: Extract the reply text from the response
- [x] Read `response.text` into a variable `reply_text`
- [x] If it's `None` or missing (use `getattr(response, "text", None)`), set `reply_text = ""`

**Why check?** The docstring says return `""` when there's no text. It's rare, but possible if Gemini refuses or returns nothing.

---

## Step 6: Extract token counts from usage_metadata
- [x] Get `usage = response.usage_metadata`
- [x] Build the dict: `{"input_tokens": usage.prompt_token_count, "output_tokens": usage.candidates_token_count, "total_tokens": usage.total_token_count}`
- [x] If `usage_metadata` is missing, log a warning and return `{"input_tokens": 0, "output_tokens": 0, "total_tokens": 0}`

**Why handle missing metadata?** It shouldn't happen, but if it does, returning zeroes is safer than crashing. The student will see the zeros in the output and know something's wrong.

---

## Step 7: Return the final dict
- [x] Return `{"reply": reply_text, "usage_metadata": {...}, "duration": duration}`

---

## Step 8: Verify the structure
- [x] Re-read the function to confirm:
  - The `@traceable` decorator is untouched
  - The function signature is unchanged
  - All imports are used correctly (genai, types, os, time, tenacity)
  - No API key is logged or printed
