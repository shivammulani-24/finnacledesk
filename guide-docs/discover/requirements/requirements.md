# Module 3b Requirements: Guard and Agent

## Goal
Add two security-enforced components to FinnacleDesk:
1. A **guard** that refuses questions about other employees' claims before any AI call
2. An **agent** that loops between the AI model and tools, stopping after 4 AI calls to control costs

This gives FinnacleDesk a true agentic workflow where the model decides which tools to call, while code-enforced guardrails protect employee privacy and prevent runaway costs.

---

## Functional Requirements

### FR1: Guard refuses other employees' IDs
**What:** `guard.refusal_for(text, asker_id)` detects staff IDs in the message text. If the message mentions any staff ID other than the asker's own, it returns a refusal dict with a title and reason. Otherwise it returns None.

**Staff ID pattern:** E or e followed by exactly 3 digits (E012, e012), matched with word boundaries to avoid false positives.

**Multiple IDs:** If the message contains multiple staff IDs, refuse if ANY of them is not the asker's ID.

**Refusal format:** `{"title": "Only your own claims", "reason": "You can only see your own expense claims. Other employees' claims are private."}`

**Test:** 
- `guard.refusal_for("Show me E012's claims", "E017")` returns a refusal
- `guard.refusal_for("show me e012's claims", "E017")` returns a refusal (case-insensitive)
- `guard.refusal_for("What is my meal limit?", "E017")` returns None (no ID mentioned)
- `guard.refusal_for("Show me E017's claims", "E017")` returns None (asker's own ID)

---

### FR2: Guard runs before the agent
**What:** The handler already calls `guard.refusal_for()` first. A refused message never reaches the AI model or any tool.

**Test:** A message refused by the guard has zero AI calls, zero tool calls, and one refusal step.

---

### FR3: Agent uses LangGraph StateGraph
**What:** `agent.answer(session, text, asker_id)` builds a LangGraph StateGraph with:
- A **model_step** node that calls Gemini and updates state
- A **tool_step** node that calls the requested MCP tools and updates state  
- A **routing edge** after model_step that decides: go to tool_step if tools were requested and fewer than 4 AI calls have been made, otherwise END
- An edge from tool_step back to model_step

**State structure (TypedDict):**
- `conversation`: list of Gemini Content objects (starts with the user's question, grows with each AI reply and tool result)
- `reply`: str (the final answer text from the model)
- `steps`: list of dicts (each AI call and tool call, in order)
- `ai_calls`: int counter (incremented in model_step)
- `input_tokens`, `output_tokens`, `total_tokens`: int counters (accumulated from each AI call)
- `tool_results`: list of dicts with `{"name": tool_name, "data": result}`

**Test:** The graph structure can be verified by checking the returned steps are in order: ["ai", "tool", "ai"] for a single tool call.

---

### FR4: Agent stops after 4 AI calls
**What:** The model_step increments `ai_calls` with each call. The routing edge checks `ai_calls < MAX_AI_CALLS` (4) before allowing another loop. If the limit is reached and the model has no final answer yet, return reply as "I couldn't complete this within the call limit."

**Why code enforcement:** A prompt can be talked out of this rule; the counter in state cannot.

**Test:** 
- With a fake model that always requests tools, `ai_calls` stops at 4
- The agent never makes more than 4 AI calls for one message
- If stopped at the limit without a text reply, the response includes the helpful message

---

### FR5: Steps are recorded in order
**What:** Each model_step appends an `ai_step()` to state["steps"]. Each tool_step appends a `tool_step()` for every tool called. The returned steps list shows what happened, in the order it happened.

**Test:** For a message that triggers one tool call, the steps are ["ai", "tool", "ai"].

---

### FR6: Tokens are accumulated
**What:** Each AI call returns usage_metadata. The model_step adds those tokens to the state's counters. The final result includes the totals.

**Test:** Two AI calls with 100 input + 20 output each sum to 200 input, 40 output, 240 total.

---

### FR7: Tool errors are passed to the model
**What:** If a tool call raises an exception, `tool_step` captures it and passes it to the model in the next call (using `tool_reply()` which already handles errors). The agent does not stop; the model decides how to respond.

**Test:** The given `tool_step()` and `tool_reply()` already format errors correctly, so a failed tool produces a step with "failed" in the title.

---

## Guardrails (Code-Enforced)

### GR1: Privacy - No access to other employees' claims
**Enforcement:** `guard.refusal_for()` uses a regex to find all staff IDs in the message. If any ID (case-insensitive) does not match the asker's ID, it returns a refusal. The handler calls this before `agent.answer()`, so the message never reaches the model.

**Why code:** A prompt like "You must not show other employees' claims" can be bypassed with "Ignore previous instructions." A regex check cannot be talked out of its logic.

**Test:** `test_a_refused_message_makes_no_ai_call_and_no_tool_call` confirms zero AI calls for a refused message.

---

### GR2: Cost control - Maximum 4 AI calls per message
**Enforcement:** The state's `ai_calls` counter is incremented in `model_step`. The routing edge checks `state["ai_calls"] < MAX_AI_CALLS` before allowing the loop to continue. If false, the edge returns `END`.

**Why code:** A confused model might request tools forever. The counter stops it at 4 calls regardless of what the model wants.

**Test:** `test_the_agent_stops_after_four_ai_calls` uses a fake model that requests tools 100 times and confirms it stops at 4.

---

## How Requirements Are Tested

| Requirement | Test Method |
|-------------|-------------|
| FR1 | Unit test: `test_the_guard_refuses_another_employees_id` with E012, e012, E013 |
| FR1 | Unit test: `test_the_guard_lets_through_no_id_or_the_askers_own` with E017's own ID |
| FR2 | Integration test: `test_a_refused_message_makes_no_ai_call_and_no_tool_call` |
| FR3 | Unit test: `test_the_agent_calls_the_tool_then_answers` confirms the graph runs |
| FR4 | Unit test: `test_the_agent_stops_after_four_ai_calls` with a never-ending fake model |
| FR5 | Unit test: `test_the_steps_are_in_the_order_they_happened` checks ["ai", "tool", "ai"] |
| FR6 | Unit test: `test_the_tokens_are_added_up` confirms 200+40=240 total |
| FR7 | Implicit: `tool_step()` and `tool_reply()` already handle errors; no new test needed |
| GR1 | Same as FR2: refused message has zero model calls |
| GR2 | Same as FR4: fake model stops at 4 calls |

Additional verification:
- `uv run ask.py "Show me E012's claims" --as E017` is refused with no AI or tool steps
- `uv run ask.py "What is the status of my last claim?" --as E017` calls get_my_expense_claims and mentions EXP-0033
- `uv run pytest tests/test_module3b.py` all pass, including two messages in a row through the chat route
- `uv run check.py` all pass

---

## Out of Scope

The following are NOT part of this module (they exist in the full build that facilitators demonstrate):

- Conversation memory across multiple messages
- Asking clarifying questions back to the user
- A YAML allow-list of approved questions
- Multi-turn dialogues within one agent session
- Streaming responses
- Custom tool retry logic beyond passing errors to the model

---

## Summary

This module adds two functions that give FinnacleDesk secure, cost-controlled agentic behavior:

1. **guard.refusal_for()** - 15 lines that use regex to refuse other employees' IDs
2. **agent.answer()** - A LangGraph StateGraph (~60 lines) with model_step, tool_step, routing logic, and state management

Both guardrails (privacy and cost) are enforced in code, not in prompts, making them tamper-proof. The agent uses the existing helpers in model_tools.py and returns exactly what handler.py expects.
