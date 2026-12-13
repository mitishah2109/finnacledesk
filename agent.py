"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time
from typing import Any, TypedDict

from google.genai import types
from langgraph.graph import END, StateGraph
from mcp import ClientSession

from model_tools import ai_step, call_model, call_tool, list_tools, tool_reply, tool_step as make_tool_step

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


class State(TypedDict):
    """The state passed between nodes in the agent graph."""
    conversation: list[types.Content]
    ai_calls: int
    input_tokens: int
    output_tokens: int
    total_tokens: int
    steps: list[dict[str, Any]]
    tool_results: list[dict[str, Any]]
    reply: str
    asker_id: str
    session: ClientSession
    tool_calls: list[types.FunctionCall]


async def answer(session: ClientSession, text: str, asker_id: str) -> dict:
    """Answer one message with a LangGraph StateGraph: a model step, a tool step, and a routing edge.

    Start the conversation with the employee's message:
        [types.Content(role="user", parts=[types.Part(text=text)])]
    After the model step, the edge goes to the tool step if the model asked for tools (and fewer
    than MAX_AI_CALLS calls have been made), otherwise it ends. After the tool step, go back to the
    model. Change state only inside the steps; LangGraph ignores state changed in an edge.

    Return a dict with:
    - reply: the model's final text ("" if it stopped at the limit without one);
    - steps: the "What I did" lines in the order they happened (use ai_step() and tool_step());
    - ai_calls, input_tokens, output_tokens, total_tokens: summed over the AI calls;
    - tool_results: a list of {"name": tool name, "data": what the tool returned}.
    """
    
    async def model_step(state: State) -> State:
        """Call the AI model with available tools."""
        tools = await list_tools(state["session"])
        result = await call_model(state["conversation"], tools)
        
        # Append the model's Content object unchanged
        state["conversation"].append(result["content"])
        
        # Update counters
        state["ai_calls"] += 1
        state["input_tokens"] += result["usage_metadata"]["input_tokens"]
        state["output_tokens"] += result["usage_metadata"]["output_tokens"]
        state["total_tokens"] += result["usage_metadata"]["total_tokens"]
        
        # Append step
        state["steps"].append(ai_step(state["ai_calls"], result))
        
        # Store reply if model gave text
        if result["text"]:
            state["reply"] = result["text"]
        
        # Store tool calls for routing
        state["tool_calls"] = result["tool_calls"]
        
        return state
    
    async def tool_step(state: State) -> State:
        """Call the requested tools and collect results."""
        calls_and_results = []
        
        for tool_call in state["tool_calls"]:
            start = time.time()
            try:
                result = await call_tool(state["session"], tool_call.name, tool_call.args, state["asker_id"])
                calls_and_results.append((tool_call, result))
                seconds = time.time() - start
                
                # Append step
                state["steps"].append(make_tool_step(tool_call.name, result, seconds))
                
                # Store tool result if it's data (dict or list)
                if isinstance(result, (dict, list)):
                    state["tool_results"].append({"name": tool_call.name, "data": result})
            except Exception as e:
                calls_and_results.append((tool_call, e))
                seconds = time.time() - start
                state["steps"].append(make_tool_step(tool_call.name, e, seconds))
        
        # Append tool results to conversation
        state["conversation"].append(tool_reply(calls_and_results))
        
        # Clear tool_calls so routing doesn't loop
        state["tool_calls"] = []
        
        return state
    
    def should_continue(state: State) -> str:
        """Route to tool_step if tools were requested and we haven't hit the limit, else END."""
        if state["tool_calls"] and state["ai_calls"] < MAX_AI_CALLS:
            return "tool_step"
        return END
    
    # Build the graph
    graph = StateGraph(State)
    graph.add_node("model_step", model_step)
    graph.add_node("tool_step", tool_step)
    graph.add_conditional_edges("model_step", should_continue, {"tool_step": "tool_step", END: END})
    graph.add_edge("tool_step", "model_step")
    graph.set_entry_point("model_step")
    
    compiled = graph.compile()
    
    # Initial state
    initial_state: State = {
        "conversation": [types.Content(role="user", parts=[types.Part(text=text)])],
        "ai_calls": 0,
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "steps": [],
        "tool_results": [],
        "reply": "",
        "asker_id": asker_id,
        "session": session,
        "tool_calls": [],
    }
    
    # Run the graph
    final_state = await compiled.ainvoke(initial_state)
    
    # Return result
    return {
        "reply": final_state["reply"],
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["input_tokens"],
        "output_tokens": final_state["output_tokens"],
        "total_tokens": final_state["total_tokens"],
        "tool_results": final_state["tool_results"],
    }
