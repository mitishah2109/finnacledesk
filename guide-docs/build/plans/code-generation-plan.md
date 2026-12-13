# Code Generation Plan for Module 3b

## Step 1: Implement guard.refusal_for()
- [x] Import `re` module at the top of guard.py
- [x] Write a regex pattern to match staff IDs: `r'\b[Ee]\d+\b'` (word boundary, E or e, one or more digits, word boundary)
- [x] Find all matches in the text with `re.findall()`
- [x] Normalize the asker_id and all found IDs to uppercase for comparison
- [x] If any found ID differs from the asker's normalized ID, return a dict with title and reason
- [x] Otherwise return None
- [x] Write clear refusal messages that explain the policy in plain language

## Step 2: Import dependencies in agent.py
- [x] Import `TypedDict` from `typing`
- [x] Import `StateGraph` and `END` from `langgraph.graph`
- [x] Import `Content` from `google.genai.types`
- [x] Import the helpers from model_tools: `list_tools`, `call_model`, `call_tool`, `tool_reply`, `ai_step`, `tool_step`
- [x] Import `ClientSession` from `mcp` (already there for the type hint)

## Step 3: Define the State TypedDict
- [x] Create `class State(TypedDict)` with fields:
  - `conversation`: list (of Content objects)
  - `ai_calls`: int
  - `input_tokens`: int
  - `output_tokens`: int
  - `total_tokens`: int
  - `steps`: list (of step dicts)
  - `tool_results`: list (of tool result dicts)
  - `reply`: str
  - `asker_id`: str
  - `session`: ClientSession
  - `tool_calls`: list (of FunctionCall objects, used for routing)

## Step 4: Implement model_step()
- [x] Define `async def model_step(state: State) -> State`
- [x] Get tools with `await list_tools(state["session"])`
- [x] Call the model with `await call_model(state["conversation"], tools)`
- [x] Append the model's Content to state["conversation"]
- [x] Increment state["ai_calls"] by 1
- [x] Sum tokens: add result["usage_metadata"] values to state's token counters
- [x] Append an ai_step to state["steps"]
- [x] If result["text"] is not empty, store it in state["reply"]
- [x] Store result["tool_calls"] in state["tool_calls"] for the routing edge
- [x] Return the updated state

## Step 5: Implement tool_step()
- [x] Define `async def tool_step(state: State) -> State`
- [x] Get the tool_calls from state (stored by model_step)
- [x] For each tool_call, call `await call_tool(state["session"], call.name, call.args, state["asker_id"])`
- [x] Measure time for each tool call
- [x] Collect results as a list of (tool_call, result_or_exception) tuples
- [x] For each result, append a tool_step dict to state["steps"]
- [x] For successful tool calls where result is a dict or list, append `{"name": call.name, "data": result}` to state["tool_results"]
- [x] Append `tool_reply(calls_and_results)` to state["conversation"]
- [x] Clear state["tool_calls"] so the routing edge doesn't loop
- [x] Return the updated state

## Step 6: Implement routing function
- [x] Define `def should_continue(state: State) -> str`
- [x] If state["tool_calls"] has items AND state["ai_calls"] < MAX_AI_CALLS, return "tool_step"
- [x] Otherwise return END

## Step 7: Build and run the graph
- [x] In `answer()`, create initial state dict with:
  - conversation starting with the user's message: `[Content(role="user", parts=[Part(text=text)])]`
  - ai_calls = 0, all token counters = 0
  - steps = [], tool_results = []
  - reply = "", asker_id = asker_id, session = session, tool_calls = []
- [x] Create `StateGraph(State)`
- [x] Add node "model_step" with model_step function
- [x] Add node "tool_step" with tool_step function
- [x] Add conditional edge from "model_step" using should_continue function, mapping "tool_step" -> "tool_step" and END -> END
- [x] Add edge from "tool_step" back to "model_step"
- [x] Set entry point to "model_step"
- [x] Compile the graph
- [x] Invoke with initial state: `result = await graph.ainvoke(initial_state)`
- [x] Return a dict with reply, steps, ai_calls, input_tokens, output_tokens, total_tokens, and tool_results from the final state

## Step 8: Verify implementation
- [x] Check that state changes happen only inside node functions, not in the routing function
- [x] Check that Content objects are appended unchanged (not recreated)
- [x] Check that steps are appended in order as operations happen
- [x] Check that the 4-call limit is enforced in the routing condition
