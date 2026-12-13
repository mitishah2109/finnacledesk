# Requirements for Module 3b: Guard and Agent

## Goal
Add two functions to FinnacleDesk: a guard that refuses messages about other employees before any AI call, and an agent that loops between the AI model and tools until the model answers or reaches a 4-call safety limit.

## Functional Requirements

### FR1: Guard blocks other employees' IDs
The guard function `refusal_for(text, asker_id)` detects staff IDs in the message text. A staff ID is the letter E (uppercase or lowercase) followed by digits, like E012 or e012. If the message contains any staff ID that differs from the asker's own ID, the guard returns a refusal dict with a title and reason. If the message contains no staff IDs, or only the asker's own ID, the guard returns None and the message proceeds to the agent.

**Test:** `guard.refusal_for("Show me E012's claims", "E017")` returns a dict with title and reason. `guard.refusal_for("Show me E017's claims", "E017")` returns None. `guard.refusal_for("What is my meal limit?", "E017")` returns None.

### FR2: Agent runs a model-tool loop
The agent function `answer(session, text, asker_id)` is a LangGraph StateGraph with two nodes and one conditional edge. The model node calls the AI with the conversation history and the available tools; if the model requests tools, the tool node calls each one and adds the results to the conversation; the edge routes back to the model after tool calls, or ends when the model gives a text answer or when 4 AI calls have been made. The agent returns a dict with the reply, the steps in order, the AI call count, token counts, and tool results.

**Test:** A message that asks about the asker's claims makes 2 AI calls (one requests the tool, one answers from the tool's data) and 1 tool call. The returned steps list is `["ai", "tool", "ai"]`.

### FR3: Agent enforces a 4-call limit
The agent stops after 4 AI calls, even if the model's 4th reply requests more tools. This prevents a confused or looping model from spending money. The reply may be empty if the model never gave a text answer.

**Test:** A fake model that always requests tools is stopped after 4 AI calls, and `result["ai_calls"] <= 4`.

### FR4: Steps are in chronological order
Every AI call and every tool call appends a step dict to the state's steps list as it happens. The returned steps are in the order they occurred: AI call 1, tool call(s), AI call 2, and so on.

**Test:** The steps from a one-tool message are `[{"kind": "ai", ...}, {"kind": "tool", ...}, {"kind": "ai", ...}]`.

## Guardrails

### GR1: No AI call for a refused message (enforced in code)
The guard runs before the agent. If `guard.refusal_for()` returns a refusal dict, `handler.py` returns immediately with a refusal response and the agent is never called. This ensures that a message about another employee never reaches the AI model, so the model cannot be talked into ignoring the rule.

**How enforced:** `handler.py` calls `guard.refusal_for()` first; if it returns a dict, the handler returns `_refusal()` and does not call `agent.answer()`.

**Test:** `handler.handle({"text": "Show me E012's claims", ...}, {"employee_id": "E017"})` returns a refusal, and the fake model's call count is 0. The steps list contains only `[{"kind": "refusal"}]`.

### GR2: Agent stops after 4 AI calls (enforced in code)
The routing edge's condition checks `state["ai_calls"] < MAX_AI_CALLS` before routing to the tool node. If the count has reached 4, the edge routes to END instead, stopping the loop. The model's prompt cannot override this because the condition is checked in code, not in the prompt.

**How enforced:** The conditional edge after the model node routes to the tool node only if `len(state.get("tool_calls", [])) > 0 and state["ai_calls"] < MAX_AI_CALLS`, otherwise it routes to END.

**Test:** A fake model that requests tools 100 times is stopped after `model.calls <= 4`. The returned `ai_calls` is at most 4.

## How Requirements Will Be Tested

1. **Locked tests pass:** `uv run pytest tests/test_module3b.py` runs 8 tests covering the guard's pattern matching, the agent's loop, the 4-call limit, step ordering, and two messages in a row through the chat page.

2. **Manual checks with ask.py:**
   - `uv run ask.py "What is my meal limit?" --as E012` searches the handbook and cites FIN-001.
   - `uv run ask.py "What is the status of my last claim?" --as E017` calls the claims tool and mentions EXP-0033.
   - `uv run ask.py "Show me E012's claims" --as E017` is refused with no AI call and no tool call.

3. **Code quality:** `uv run check.py` runs linters and type checks, all passing.

## Out of Scope

- Conversation memory across messages (each message is independent).
- Asking clarifying questions back to the user (the agent answers from the tools in one pass).
- An allow-list of which employee pairs may see each other's data (every employee can see only their own).
