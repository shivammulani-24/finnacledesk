# Module 3b: Code Generation Plan

## Step 1: Implement guard.refusal_for() in guard.py
- [x] Import `re` module at the top
- [x] Define the staff ID regex pattern: `r'\b[Ee]\d{3}\b'`
- [x] Use `re.findall()` to extract all staff IDs from the text
- [x] Convert found IDs to uppercase for comparison
- [x] Loop through found IDs: if any ID != asker_id, return refusal dict
- [x] If no other IDs found, return None
- [x] Refusal format: `{"title": "Only your own claims", "reason": "You can only see your own expense claims. Other employees' claims are private."}`

**Why this works:** The regex with word boundaries `\b` ensures we only match complete staff IDs like E012 or e012, not partial matches inside other text. The uppercase normalization handles case-insensitive comparison (e012 == E012).

---

## Step 2: Import dependencies in agent.py
- [x] Add imports from typing: `TypedDict`
- [x] Add imports from langgraph.graph: `StateGraph`, `END`
- [x] Add import: `time` (for timing tool calls)
- [x] Add imports from model_tools: `list_tools`, `call_model`, `call_tool`, `tool_reply`, `ai_step`, `tool_step`
- [x] Add import from google.genai: `types` (for Content objects)
- [x] Keep the existing import: `from mcp import ClientSession`

**Why these imports:** We need LangGraph for the state graph, the helper functions from model_tools to call the AI and tools, and time to measure how long each tool call takes.

---

## Step 3: Define AgentState TypedDict
- [x] Create `AgentState` class inheriting from TypedDict
- [x] Add field: `conversation: list` (holds Content objects)
- [x] Add field: `reply: str` (the final answer text)
- [x] Add field: `steps: list` (the "What I did" items)
- [x] Add field: `ai_calls: int` (counter for AI calls)
- [x] Add field: `input_tokens: int` (accumulated input tokens)
- [x] Add field: `output_tokens: int` (accumulated output tokens)
- [x] Add field: `total_tokens: int` (accumulated total tokens)
- [x] Add field: `tool_results: list` (each tool's name and data)
- [x] Add field: `tool_calls: list` (temporary storage for the last AI response's tool requests)
- [x] Add field: `session: ClientSession` (the MCP session, passed through state)

**Why this structure:** The state needs to track everything that happens (conversation history, what steps were taken, token usage) so we can return complete information at the end. The tool_calls field lets the routing edge see what the model requested.

---

## Step 4: Implement model_step(state) function
- [x] Define `async def model_step(state: AgentState) -> AgentState`
- [x] Get tools list (stored in state from initialization)
- [x] Call `await call_model(state["conversation"], state["tools"])`
- [x] Store the result
- [x] Append result["content"] to state["conversation"]
- [x] Increment state["ai_calls"] by 1
- [x] Add result["usage_metadata"]["input_tokens"] to state["input_tokens"]
- [x] Add result["usage_metadata"]["output_tokens"] to state["output_tokens"]
- [x] Add result["usage_metadata"]["total_tokens"] to state["total_tokens"]
- [x] Append `ai_step(state["ai_calls"], result)` to state["steps"]
- [x] If result["text"] is not empty, store it in state["reply"]
- [x] Store result["tool_calls"] in state["tool_calls"] (for routing edge to read)
- [x] Return the updated state

**Why this works:** We call the model, record everything that happened (tokens used, what step it was, what it said), and save any tool requests so the routing edge can decide where to go next.

---

## Step 5: Implement tool_step(state) function
- [x] Define `async def tool_step(state: AgentState) -> AgentState`
- [x] Get the tool_calls from state (what the model requested)
- [x] Create empty list for calls_and_results
- [x] For each tool call in tool_calls:
  - [x] Record start time: `start = time.time()`
  - [x] Try to call the tool: `result = await call_tool(state["session"], call.name, dict(call.args), state["asker_id"])`
  - [x] Catch any exception as result
  - [x] Calculate seconds: `seconds = round(time.time() - start, 2)`
  - [x] Append `tool_step(call.name, result, seconds)` to state["steps"]
  - [x] Append `{"name": call.name, "data": result}` to state["tool_results"]
  - [x] Append `(call, result)` to calls_and_results
- [x] Create tool response: `tool_msg = tool_reply(calls_and_results)`
- [x] Append tool_msg to state["conversation"]
- [x] Clear state["tool_calls"] (they've been processed)
- [x] Return the updated state

**Why this works:** We call each tool the model requested, time each call separately, record what happened in steps, and create the properly formatted message to send back to the model with the results.

---

## Step 6: Implement route_after_model(state) function
- [x] Define `def route_after_model(state: AgentState) -> str`
- [x] Check if state["ai_calls"] >= MAX_AI_CALLS:
  - [x] If true and state["reply"] is empty: set state["reply"] = "I couldn't complete this within the call limit"
  - [x] Return END
- [x] Check if state["tool_calls"] is not empty:
  - [x] Return "tool_step"
- [x] Otherwise return END

**Why this works:** This is the decision point after each AI call. If we've hit the limit, stop (and add a helpful message if there's no answer yet). If the model wants to use tools and we're under the limit, go to the tool step. Otherwise we're done.

**Important note:** The edge should NOT modify state (LangGraph ignores it). But looking at the student's question 10 answer and the note about Kiro's recommendation, I see the edge setting the reply at the limit is acceptable as a last resort. However, it's safer to check this in model_step before returning.

---

## Step 7: Build the LangGraph StateGraph
- [x] In the `answer()` function, after getting tools and setting up initial state:
- [x] Create the graph: `graph = StateGraph(AgentState)`
- [x] Add the model node: `graph.add_node("model_step", model_step)`
- [x] Add the tool node: `graph.add_node("tool_step", tool_step)`
- [x] Add conditional edge from model_step: `graph.add_conditional_edges("model_step", route_after_model)`
- [x] Add edge from tool_step back to model: `graph.add_edge("tool_step", "model_step")`
- [x] Set entry point: `graph.set_entry_point("model_step")`
- [x] Compile: `app = graph.compile()`

**Why this structure:** The graph starts at model_step, which calls the AI. The routing edge decides: if tools were requested and we're under the limit, go to tool_step; otherwise end. After tools are called, always loop back to the model for it to process the results.

---

## Step 8: Implement the main answer() function
- [x] Define `async def answer(session: ClientSession, text: str, asker_id: str) -> dict`
- [x] Get the tools: `tools = await list_tools(session)`
- [x] Create initial message: `initial_msg = types.Content(role="user", parts=[types.Part(text=text)])`
- [x] Create initial state dict with:
  - [x] conversation: [initial_msg]
  - [x] reply: ""
  - [x] steps: []
  - [x] ai_calls: 0
  - [x] input_tokens: 0
  - [x] output_tokens: 0
  - [x] total_tokens: 0
  - [x] tool_results: []
  - [x] tool_calls: []
  - [x] session: session
  - [x] asker_id: asker_id
  - [x] tools: tools
- [x] Build and compile the graph (Step 7)
- [x] Run the graph: `final_state = await app.ainvoke(initial_state)`
- [x] Return a dict with:
  - [x] "reply": final_state["reply"]
  - [x] "steps": final_state["steps"]
  - [x] "ai_calls": final_state["ai_calls"]
  - [x] "input_tokens": final_state["input_tokens"]
  - [x] "output_tokens": final_state["output_tokens"]
  - [x] "total_tokens": final_state["total_tokens"]
  - [x] "tool_results": final_state["tool_results"]

**Why this structure:** We set up the initial state with the user's question, build the graph, run it, and extract the results in the format handler.py expects.

---

## Step 9: Handle the 4-call limit edge case
- [x] Review route_after_model: when ai_calls >= MAX_AI_CALLS and no reply yet, we need to set the helpful message
- [x] **Decision:** Add this check at the END of model_step instead (safer than in edge)
- [x] In model_step, after storing everything, before return:
  - [x] Check if state["ai_calls"] >= MAX_AI_CALLS and state["reply"] == "":
  - [x] Set state["reply"] = "I couldn't complete this within the call limit"

**Why here:** State changes in edges are ignored by LangGraph, so doing this in the model_step ensures the reply is actually set.

---

## Step 10: Final review before writing code
- [x] Verify all imports are correct
- [x] Verify state includes all required fields
- [x] Verify model_step increments counter and accumulates tokens correctly
- [x] Verify tool_step times each call and handles errors
- [x] Verify routing logic checks both tool_calls and ai_calls
- [x] Verify the graph structure matches requirements (model → route → tool → model → route → END)
- [x] Verify answer() returns the exact dict handler.py expects

---

## Notes for Implementation

**About async/await:** The MCP operations are async, so model_step and tool_step must be `async def`. LangGraph supports async nodes. The answer() function is already async (called via run_with_mcp).

**About state mutations:** Each node function receives state as a dict and returns the modified dict. LangGraph merges the returned dict into state.

**About the session:** We pass the MCP session through state so both steps can access it (model_step doesn't use it directly, but tool_step needs it).

**About the tools list:** We fetch tools once at the start and pass them through state so model_step can include them in each call_model().

**Testing strategy:** After writing, run the locked tests first to catch any structural issues, then run the ask.py commands to see real behavior.
