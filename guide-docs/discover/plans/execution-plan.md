# Module 3b Execution Plan

## Overview
This module fills two empty functions in existing files. No new files are created, and the given files remain unchanged. The work is straightforward: one small guard function and one LangGraph agent.

---

## Files to Change

### 1. `guard.py`
**Current state:** Contains an empty `refusal_for(text, asker_id)` function that raises NotImplementedError.

**Changes:**
- Add a regex pattern to find staff IDs: `\b[Ee]\d{3}\b` (word boundaries prevent false matches)
- Use `re.findall()` to extract all staff IDs from the text (case-insensitive by pattern)
- Normalize IDs to uppercase for comparison with asker_id
- If any found ID doesn't match asker_id, return `{"title": "Only your own claims", "reason": "You can only see your own expense claims. Other employees' claims are private."}`
- Otherwise return None

**Lines of code:** ~15 lines

---

### 2. `agent.py`
**Current state:** Contains an empty `answer(session, text, asker_id)` function that raises NotImplementedError.

**Changes:**
- Import necessary items: `TypedDict`, `StateGraph`, `END` from langgraph, plus `time` for tool timing
- Import from `model_tools`: `list_tools`, `call_model`, `call_tool`, `tool_reply`, `ai_step`, `tool_step`
- Define `AgentState` TypedDict with: conversation (list), reply (str), steps (list), ai_calls (int), input_tokens (int), output_tokens (int), total_tokens (int), tool_results (list)
- Write `model_step(state)` function:
  - Call `call_model(state["conversation"], tools)` 
  - Append the returned content to conversation
  - Increment ai_calls
  - Accumulate tokens
  - Append `ai_step()` to steps
  - If the result has text, store it in reply
  - Store tool_calls in state for the edge to read
  - Return updated state
- Write `tool_step(state)` function:
  - For each tool call in the last AI response:
    - Time the call: `start = time.time()`
    - Call `call_tool(session, name, args, asker_id)`, catching exceptions
    - Calculate seconds: `time.time() - start`
    - Append `tool_step(name, result, seconds)` to steps
    - Append `{"name": name, "data": result}` to tool_results
  - Create tool_reply message from results and append to conversation
  - Return updated state
- Write `route_after_model(state)` function:
  - If state has tool_calls AND ai_calls < MAX_AI_CALLS: return "tool_step"
  - If ai_calls >= MAX_AI_CALLS and no reply yet: set reply to "I couldn't complete this within the call limit"
  - Return END
- Build the graph:
  - Create StateGraph with AgentState
  - Add nodes: "model_step" and "tool_step"
  - Add conditional edge from "model_step" using route_after_model
  - Add edge from "tool_step" back to "model_step"
  - Set "model_step" as entry point
  - Compile the graph
- In `answer()`:
  - Get tools from `list_tools(session)`
  - Create initial state with the user's message in conversation
  - Run the graph
  - Extract final state
  - Return dict with reply, steps, ai_calls, tokens, and tool_results

**Lines of code:** ~70 lines

---

## Tests to Write

**None.** The locked test file `tests/test_module3b.py` already contains all necessary tests:
- Guard refuses other employee IDs (3 parametrized cases)
- Guard allows no ID or asker's own ID (3 parametrized cases)
- Refused message makes no AI or tool call
- Agent calls tool then answers
- Steps are in order
- Tokens are accumulated
- Agent stops after 4 AI calls
- Two messages in a row through chat page route

We will verify with:
- `uv run pytest tests/test_module3b.py`
- `uv run ask.py` commands as specified in success criteria
- `uv run check.py`

---

## What We Will NOT Do

Following the module prompt and requirements:

1. **No conversation memory** - Each message starts fresh; no history is kept between messages (full build only)
2. **No questions back to user** - The agent answers from available tools or says it cannot (full build only)
3. **No YAML allow-list** - No pre-approved question list (full build only)
4. **No new test files** - The locked tests cover everything needed
5. **No changes to given files** - `mcp_runtime.py`, `model_tools.py`, `handler.py`, and the test file stay as they are
6. **No additional features** - Stick to the two functions only

---

## Order of Work

1. **Fill `guard.refusal_for()`** - Simple regex check, 15 lines
2. **Fill `agent.answer()`** - LangGraph StateGraph with model and tool steps, 70 lines
3. **Run tests** - Verify all pass
4. **Run ask.py commands** - Manual verification of behavior
5. **Run check.py** - Ensure all checks pass

---

## Dependencies

All required packages are already installed:
- `langgraph==1.2.16` (pinned in pyproject.toml)
- `google-genai` (for Gemini)
- `mcp==1.30.0` (for MCP client)
- Standard library: `re`, `time`, `typing`

No new dependencies are needed.

---

## Risk Assessment

**Low risk:**
- Changes are isolated to two functions in two files
- Existing tests define exact behavior
- Helper functions in `model_tools.py` handle all complex operations (calling Gemini, calling tools, formatting results)
- No database changes, no API changes, no UI changes
- Tests include fake model for deterministic verification

**Potential issues:**
- LangGraph state management: edges must not modify state (mitigation: follow the rule strictly)
- Token accumulation: ensure usage_metadata keys exist (mitigation: use `.get()` with defaults)
- Tool call timing: ensure we time each tool separately (mitigation: start/end times in the loop)

---

## Success Criteria

This plan is complete when:
1. `guard.py` has ~15 lines implementing refusal logic
2. `agent.py` has ~70 lines implementing LangGraph agent
3. All tests in `tests/test_module3b.py` pass
4. Manual ask.py tests show correct behavior
5. `uv run check.py` passes all checks
