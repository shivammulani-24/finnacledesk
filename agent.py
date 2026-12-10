"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time
from typing import TypedDict

from google.genai import types
from langgraph.graph import StateGraph, END
from mcp import ClientSession

from model_tools import list_tools, call_model, call_tool, tool_reply, ai_step, tool_step as format_tool_step

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


class AgentState(TypedDict):
    """State tracked through the agent's execution."""
    conversation: list  # List of Content objects (user message, AI replies, tool results)
    reply: str  # Final answer text from the model
    steps: list  # "What I did" items in order (ai_step and tool_step dicts)
    ai_calls: int  # Counter for AI calls made
    input_tokens: int  # Accumulated input tokens
    output_tokens: int  # Accumulated output tokens
    total_tokens: int  # Accumulated total tokens
    tool_results: list  # List of {"name": tool_name, "data": result}
    tool_calls: list  # Temporary: tool requests from the last AI call (for routing)
    session: ClientSession  # MCP session (passed through for tool calls)
    asker_id: str  # Employee ID making the request
    tools: list  # Available tools (fetched once, used in every AI call)


async def model_step(state: AgentState) -> AgentState:
    """Call the AI model and update state with its response."""
    # Call the model with current conversation and available tools
    result = await call_model(state["conversation"], state["tools"])
    
    # Append the model's response to the conversation
    state["conversation"].append(result["content"])
    
    # Increment AI call counter
    state["ai_calls"] += 1
    
    # Accumulate token usage
    usage = result["usage_metadata"]
    state["input_tokens"] += usage["input_tokens"]
    state["output_tokens"] += usage["output_tokens"]
    state["total_tokens"] += usage["total_tokens"]
    
    # Record this step
    state["steps"].append(ai_step(state["ai_calls"], result))
    
    # Store the reply if the model gave text
    if result["text"]:
        state["reply"] = result["text"]
    
    # Store tool calls for routing decision
    state["tool_calls"] = result["tool_calls"]
    
    # If we've hit the limit and still no reply, set a helpful message
    if state["ai_calls"] >= MAX_AI_CALLS and not state["reply"]:
        state["reply"] = "I couldn't complete this within the call limit"
    
    return state


async def tool_step(state: AgentState) -> AgentState:
    """Call the requested tools and update state with their results."""
    calls_and_results = []
    
    for call in state["tool_calls"]:
        start = time.time()
        
        # Call the tool, catching any errors
        try:
            result = await call_tool(state["session"], call.name, dict(call.args), state["asker_id"])
        except Exception as e:
            result = e
        
        seconds = round(time.time() - start, 2)
        
        # Record this tool call
        state["steps"].append(format_tool_step(call.name, result, seconds))
        state["tool_results"].append({"name": call.name, "data": result})
        calls_and_results.append((call, result))
    
    # Create the tool result message for the model
    tool_msg = tool_reply(calls_and_results)
    state["conversation"].append(tool_msg)
    
    # Clear tool_calls (they've been processed)
    state["tool_calls"] = []
    
    return state


def route_after_model(state: AgentState) -> str:
    """Decide where to go after a model call: to tools, or end."""
    # If we've hit the AI call limit, stop
    if state["ai_calls"] >= MAX_AI_CALLS:
        return END
    
    # If the model requested tools, go process them
    if state["tool_calls"]:
        return "tool_step"
    
    # Otherwise we're done
    return END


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
    # Get available tools from the MCP server
    tools = await list_tools(session)
    
    # Create the initial user message
    initial_msg = types.Content(role="user", parts=[types.Part(text=text)])
    
    # Initialize state
    initial_state = {
        "conversation": [initial_msg],
        "reply": "",
        "steps": [],
        "ai_calls": 0,
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "tool_results": [],
        "tool_calls": [],
        "session": session,
        "asker_id": asker_id,
        "tools": tools,
    }
    
    # Build the graph
    graph = StateGraph(AgentState)
    graph.add_node("model_step", model_step)
    graph.add_node("tool_step", tool_step)
    graph.add_conditional_edges("model_step", route_after_model)
    graph.add_edge("tool_step", "model_step")
    graph.set_entry_point("model_step")
    
    # Compile and run
    app = graph.compile()
    final_state = await app.ainvoke(initial_state)
    
    # Return in the format handler.py expects
    return {
        "reply": final_state["reply"],
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["input_tokens"],
        "output_tokens": final_state["output_tokens"],
        "total_tokens": final_state["total_tokens"],
        "tool_results": final_state["tool_results"],
    }
