# Module 1 — Requirement Verification Questions

Before I write the requirements document, please answer these questions.
Fill in your answer on the `[Answer]:` line under each one.

---

**Q1. What should `call_gemini()` return when Gemini's response has no text?**

The docstring says `reply` should be `""` (empty string) when there is no text.
Is that the right behaviour, or should it raise an error instead?

- A. Return `""` for the reply *(recommended — matches the docstring, and `handler.py` will still have a `usage` block)*
- B. Raise `GeminiAPIError`
- C. Return a fixed fallback string like `"No response."`
- D. Other (please describe)

[Answer]:A

---

**Q2. Should the retry kick in for *every* exception, or only for specific ones like network errors?**

The tests raise a plain `RuntimeError("503 …")`. The rule says "try again when Gemini is busy".

- A. Retry on *every* exception — simplest, matches what the tests expect *(recommended)*
- B. Retry only on `google.genai` API errors
- C. Retry only on HTTP 429/503 status codes
- D. Other (please describe)

[Answer]:A

---

**Q3. Should the duration timer cover *all* retry attempts together, or only the final successful call?**

- A. Cover all attempts together — the student sees total wall-clock time *(recommended)*
- B. Cover only the last (successful) attempt
- C. Other (please describe)

[Answer]:A

---

**Assumptions I am already making** (you don't need to answer these; just let me know if any are wrong):

1. The `MODEL_NAME` value (`"gemini-3.5-flash-lite"`) stays exactly as given in `gemini_client.py`. I will not change it, even though it may not exist yet on the live API — `check.py` and the live test will catch that.
2. The `@traceable` decorator and all imports above `call_gemini()` stay untouched.
3. `pyproject.toml` versions are not changed (the prompt says check PyPI only if I think something is wrong; nothing looks wrong).
4. The only file I write application code in is `gemini_client.py`. An optional extra test file is allowed, but I will add one only if it helps verify something the locked tests don't cover.
5. The tenacity parameters used will be exactly `stop_after_attempt(3)` and `wait_exponential(multiplier=1, min=1, max=4)`, as the rules specify.
