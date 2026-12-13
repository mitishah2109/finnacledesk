# Execution Plan for Module 3b

## Files to Change

### 1. `guard.py`
**What:** Fill in `refusal_for(text, asker_id)`.
**How:** Use a regular expression to find all staff IDs (E or e followed by digits) in the text. If any found ID differs from the asker's ID (case-insensitive comparison), return `{"title": "...", "reason": "..."}`. Otherwise return None.
**Why this order:** The guard is simpler and has no dependencies, so it goes first.

### 2. `agent.py`
**What:** Fill in `answer(session, text, asker_id)`.
**How:** 
- Define a TypedDict for the state with fields: conversation (list of Content), ai_calls (int), input_tokens, output_tokens, total_tokens (all int), steps (list), tool_results (list), reply (str), asker_id (str), session (ClientSession).
- Create a StateGraph with two nodes: `model_step` and `tool_step`.
- `model_step`: Get available tools with `list_tools(session)`, call `call_model(state["conversation"], tools)`, append the model's Content to the conversation, increment ai_calls, sum tokens, append an ai_step, store the reply text if any, and store tool_calls if any.
- `tool_step`: For each tool_call in the state, call `call_tool(session, name, args, asker_id)`, collect results, append tool_step entries, append `tool_reply(calls_and_results)` to the conversation.
- Conditional edge after model_step: route to tool_step if `tool_calls` exist and `ai_calls < MAX_AI_CALLS`, otherwise END.
- Edge from tool_step back to model_step.
- Compile the graph and invoke it with initial state.
**Why this order:** The agent depends on understanding the state flow, so it comes after the guard.

## Tests to Write

No new test files. The locked tests in `tests/test_module3b.py` cover:
- Guard pattern matching (refuses other IDs, allows asker's own or none)
- Agent loop (model calls tool, then answers)
- 4-call limit
- Step ordering
- Token summing
- Two messages through the chat route

## Tests to Run

1. `uv run pytest tests/test_module3b.py` — all 8 tests must pass
2. `uv run ask.py "What is my meal limit?" --as E012` — should cite FIN-001
3. `uv run ask.py "What is the status of my last claim?" --as E017` — should mention EXP-0033
4. `uv run ask.py "Show me E012's claims" --as E017` — should refuse with no AI or tool call
5. `uv run check.py` — all linters must pass

## What We Will Not Do

- Change any given files (`handler.py`, `model_tools.py`, `mcp_runtime.py`, `tests/test_module3b.py`)
- Add conversation memory (each message is independent)
- Add clarifying questions back to the user
- Add an allow-list for which employees can see each other's data
- Add new MCP tools
- Change the LangGraph version from 1.2.16

## Work Scope

This is one unit of work: two functions in two files. The guard is about 10 lines of regex matching. The agent is about 80-100 lines including the TypedDict, the two node functions, the routing function, and the graph setup. Both are straightforward implementations of the requirements.
