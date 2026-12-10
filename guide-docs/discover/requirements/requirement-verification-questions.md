# Module 3b: Requirement Verification Questions

## Question 1: Staff ID format matching
The guard must detect staff IDs like E012 or e012 in the message text. Should it:

A. Match only the exact patterns `E\d{3}` and `e\d{3}` (3 digits exactly)
B. Match any pattern starting with E or e followed by digits (variable length)
C. Use a word boundary check to avoid matching inside other words (like "E012abc")
D. Other (please describe)

**Recommended:** A and C combined - match E or e followed by exactly 3 digits, with word boundaries to avoid false positives in longer strings.

**Why:** The employee data shows IDs like E012, E017, etc. (always 3 digits). Word boundaries prevent matching "E012something" as a valid ID.

[Answer]: A and C combined - match E or e followed by exactly 3 digits, with word boundaries to avoid false positives in longer strings.

---

## Question 2: Multiple staff IDs in one message
If a message contains multiple staff IDs (e.g., "Compare E012's claims with E015's claims"), should the guard:

A. Refuse if ANY of them is not the asker's ID
B. Refuse only if ALL of them are not the asker's ID
C. Allow if the asker's ID is among them (even if others are present)
D. Other (please describe)

**Recommended:** A - refuse if ANY ID is not the asker's own ID.

**Why:** The security requirement is that employees can only view their own claims. Mentioning any other employee's ID suggests intent to access their data.

[Answer]: A 

---

## Question 3: LangGraph state structure
The agent's state should track the conversation and results. What should the state TypedDict include:

A. Only: conversation (list of Contents), reply (str), steps (list), counters
B. Also include: tool_results (list of dicts with name and data)
C. Also include: usage tracking (input_tokens, output_tokens, etc.)
D. Other (please describe)

**Recommended:** C - include conversation, reply, steps, ai_calls counter, token counters, and tool_results.

**Why:** The return value from `agent.answer()` requires reply, steps, ai_calls, token counts, and tool_results. Storing these in state makes it easy to accumulate them across multiple AI and tool calls.

[Answer]: C
---

## Question 4: When the agent reaches MAX_AI_CALLS without a final answer
If the model keeps asking for tools and hits the 4-call limit without giving a text answer:

A. Return an empty reply ("")
B. Return a helpful message like "I couldn't complete this within the call limit"
C. Return the last thing the model said (even if it was empty)
D. Other (please describe)

**Recommended:** A - return an empty reply ("").

**Why:** The test `test_the_agent_stops_after_four_ai_calls` expects `result.get("reply")` which suggests it could be empty. The handler has fallback logic that shows "I couldn't answer that here" when reply is empty.

[Answer]: B

---

## Question 5: LangGraph routing logic
After a model call, the routing edge should decide where to go next. Should it:

A. Go to tool_step if tool_calls is non-empty AND ai_calls < MAX_AI_CALLS, else END
B. Go to tool_step if tool_calls is non-empty regardless of ai_calls, else END
C. Go to END if ai_calls >= MAX_AI_CALLS, else check tool_calls
D. Other (please describe)

**Recommended:** A - check both conditions: tools were requested AND we haven't hit the limit.

**Why:** We need to enforce the 4-call limit before making another AI call. If we're at the limit and the model still wants tools, we should stop (the model will have made 4 calls by then).

[Answer]: A

---

## Question 6: Tool call error handling
If a tool call fails (raises an exception), should the agent:

A. Pass the error to the model in the next call (let it see the failure)
B. Stop immediately and return an error response
C. Skip that tool and continue with others
D. Other (please describe)

**Recommended:** A - pass the error to the model as a tool result.

**Why:** The model can decide how to handle the error (e.g., try a different approach or tell the user). This is more robust than stopping completely.

[Answer]: A

---

## 7. What tone for the refusal? 
Suggested answer: "Title 'Only your own claims', reason 'You can only see your own expense claims. Other employees' claims are private.' Don't repeat the other person's ID."


## 8.  What happens at 4 AI calls?
 Suggested answer: "Stop, even if there is no reply yet. The given handler.py turns an empty reply into 'Please contact the Finance team'."

## 9. What does the agent's state keep? 
Suggested answer: "The conversation, the counters, the steps, the tool results and the reply. Everything answer() must return is built up step by step, so nothing is lost or out of order."

## 10. When does the edge go back to the model? 
Suggested answer: "The model step counts the AI calls in the state. The edge runs right after the model step and only reads that count: go to the tool step if the model asked for tools and fewer than 4 calls have been made, otherwise end. After the tool step, always go back to the model." Why: Kiro has recommended checking the limit after the tool step. Then a tool still runs at the 4th call and its result is thrown away. LangGraph also ignores any state that an edge changes, so a reply set inside an edge comes back empty.


## 11. Should the agent remember earlier messages? 
Suggested answer: "No, not in this module. Memory is in the full build only."

## 12. What if a tool fails? 
Suggested answer: "Tell the model. The given tool_reply() and tool_step() already handle a failed tool."

## Assumptions

1. **Staff ID pattern:** Employee IDs are always in the format E followed by exactly 3 digits (E012, E013, etc.), based on the employee data.

2. **Case-insensitive matching:** Users might type staff IDs in lowercase (e012), so the guard should match both E012 and e012.

3. **Tool timing:** Each tool call should be timed separately (using time.time() before and after) to report seconds in tool_step().

4. **State immutability in edges:** LangGraph edges (the routing function) should NOT modify state - they only return the next node name. All state changes happen in nodes (model_step and tool_step).

5. **Conversation structure:** The conversation starts with one user message (the employee's question) and grows as AI and tool messages are appended.

6. **MCP session scope:** The session is passed into `agent.answer()` and stays open for the entire message; we don't create new sessions.

7. **Return format:** The agent returns a plain dict (not a LangGraph state object) with the specific keys handler.py expects: reply, steps, ai_calls, tokens, and tool_results.
