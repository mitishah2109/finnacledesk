# Requirement Verification Questions for Module 3b

## Question 1: Staff ID pattern matching
When detecting another employee's staff ID in the message, should the guard:
- **A. Match any staff ID pattern (E followed by digits), regardless of whether it exists in employees.csv** (recommended)
- B. Only refuse if the ID exists in employees.csv
- C. Refuse if any E+digits pattern appears, even in words like "PE012od"
- D. Other (please describe)

**Why A is recommended:** Simpler and faster—no file read for every message. It catches typos like E099 (which may be an attempt at E012) and doesn't expose which IDs are valid.

[Answer]:A

---

## Question 2: Case-insensitive matching
The task says "people may type them in lower case too (e012)". Should the guard match:
- **A. Both uppercase (E012) and lowercase (e012)** (recommended)
- B. Only exact uppercase (E012)
- C. Any mix of case (e.g., e012, E012, E012)
- D. Other (please describe)

**Why A is recommended:** The task explicitly mentions e012 as an example, and users often type in lowercase.

[Answer]:A

---

## Question 3: Multiple staff IDs in one message
If a message contains multiple staff IDs (e.g., "Compare E012's claims with E015's"), should the guard:
- **A. Refuse if any ID in the message differs from the asker's ID** (recommended)
- B. Refuse only if all IDs differ from the asker's
- C. Allow it if the asker's own ID is also mentioned
- D. Other (please describe)

**Why A is recommended:** The requirement says "a question about another employee's claims is refused"—the presence of one other ID makes it about another employee.

[Answer]:A

---

## Question 4: Agent loop termination
When the agent reaches 4 AI calls, should it:
- **A. Stop immediately and return whatever reply the model gave last (empty string if the last turn only requested tools)** (recommended)
- B. Make one final AI call to get a text answer
- C. Return a fixed message like "I couldn't complete this request"
- D. Other (please describe)

**Why A is recommended:** The requirement says "stops after 4 AI calls"—4 means 4, not 5. The tests check that `ai_calls <= 4` and that the reply can be empty.

[Answer]:A

---

## Question 5: LangGraph state structure
The state passed between nodes should contain:
- **A. conversation (list of Content objects), ai_calls counter, tokens, steps, tool_results, reply, and asker_id** (recommended)
- B. Only the conversation history—calculate everything else at the end
- C. A simple dict with message, tools_called, and answer
- D. Other (please describe)

**Why A is recommended:** The return dict needs ai_calls, tokens (summed), steps (in order), tool_results, and reply. Building these incrementally in the nodes is cleaner than reprocessing at the end.

[Answer]:A

---

## Question 6: Routing edge logic
After the model step, the edge should route to:
- **A. Tool step if tool_calls exist AND ai_calls < MAX_AI_CALLS; otherwise END** (recommended)
- B. Tool step if tool_calls exist (ignore the call count)
- C. END if ai_calls >= MAX_AI_CALLS, regardless of whether the model gave a text answer
- D. Other (please describe)

**Why A is recommended:** This enforces the 4-call limit and handles the case where the model requests tools on the 4th call—we stop there rather than calling the tools and looping back.

[Answer]:A

---

## Assumptions

I am assuming:

1. **The guard runs synchronously** (it's a plain function, not async), so it only does pattern matching, not file I/O or tool calls.

2. **The agent is async** because it calls `call_model()` and `call_tool()`, which are both async functions.

3. **The conversation starts with the user's message** as a `types.Content(role="user", parts=[types.Part(text=text)])`, as the docstring says.

4. **The model's Content object must be appended to the conversation unchanged** after each call, because Gemini 3 needs its own thought signatures for the next call.

5. **Tool results go back to the model as a Content object** built by `tool_reply(calls_and_results)`.

6. **Steps are appended in order**: each time the model step runs, append an ai_step; each time the tool step runs, append tool_step entries for each tool called.

7. **The agent does not validate tool arguments or handle tool errors specially**—if a tool fails, that error is passed back to the model in the tool_reply, and the model decides what to do.

Please confirm your answers by filling in `[Answer]:` under each question. I'll use your answers to write the requirements document.
