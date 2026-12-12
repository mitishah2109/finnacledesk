# Module 1 Test Report

## Test 1: Locked tests (`uv run pytest tests/test_module1.py`)

**Result:** ✅ All passed

```
......s                                    [100%]
6 passed, 1 skipped in 4.34s
```

**What this proves:**
- The function returns the reply from Gemini
- Token counts are real (read from `response.usage_metadata`)
- The model, contents, and system_instruction are sent correctly
- Duration is a number ≥ 0
- One failure is retried (2 attempts total)
- Three failures raise `GeminiAPIError` after exactly 3 attempts
- The live test is skipped (no `RUN_LIVE=1`)

---

## Test 2: Live call with `ask.py`

**Command:** `uv run ask.py "What is FinnacleDesk?" --as E012`

**Result:** ✅ Success

```json
{
  "reply": "I am FinnacleDesk, the FinWorks employee service desk assistant. I am here to help you with HR, IT, and internal support queries. How can I assist you today?",
  "steps": [
    {
      "kind": "ai",
      "title": "Asked Gemini",
      "seconds": 1.59,
      "tokens": 81
    }
  ],
  "usage": {
    "ai_calls": 1,
    "input_tokens": 44,
    "output_tokens": 37,
    "total_tokens": 81,
    "seconds": 1.59
  }
}
```

**What this proves:**
- The real Gemini API is called successfully
- Token counts are all > 0: input_tokens=44, output_tokens=37, total_tokens=81
- Duration is measured (1.59 seconds)
- The employee gets a helpful reply

---

## Test 3: Verification script (`uv run check.py`)

**Result:** ✅ All 7 checks passed

```
Results: 7/7 checks passed
✓ All checks passed! FinnacleDesk is ready to use.
```

**The checks:**
1. PASS: All .env settings have values
2. PASS: GET / returns the chat page
3. PASS: GET /api/employees returns staff list
4. PASS: POST /api/chat returns reply, steps, usage
5. PASS: Gemini answers test question
6. PASS: LangSmith tracing is configured
7. PASS: handle() returns a reply

---

## Test 4: Manual test of POST /api/chat route

**Result:** ✅ Success

```
Status: 200
Reply: Hello! I'm FinnacleDesk, the FinWorks employee service desk assistant. How can I help you today?
Steps: 1 steps
Usage: {'ai_calls': 1, 'input_tokens': 44, 'output_tokens': 24, 'total_tokens': 68, 'seconds': 1.01}
```

**What this proves:**
- The chat endpoint works end-to-end
- The response has `reply`, `steps`, and `usage`
- Token counts are real and > 0
- Duration is measured

---

## Summary

All four tests pass. The `call_gemini()` function:
- Talks to Gemini using the correct API call
- Returns the reply, real token counts, and duration
- Retries on failure (up to 3 attempts)
- Raises `GeminiAPIError` after all retries fail
- Never exposes the API key

**The module is complete.**
