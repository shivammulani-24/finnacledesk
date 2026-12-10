# Module 3b Test Report

## Test Execution Summary

All tests passed successfully. The guard correctly refuses questions about other employees' claims before any AI call, and the agent loops between the AI model and tools with proper cost controls.

---

## 1. Unit Tests (pytest)

**Command:** `uv run pytest tests/test_module3b.py`

**Result:**
```
............                                                             [100%]
12 passed in 13.09s
```

**All 12 tests passed:**
- Guard refuses other employee IDs (E012, e012, E013)
- Guard allows no ID or asker's own ID
- Refused message makes no AI call and no tool call
- Agent calls tool then answers
- Steps are in the order they happened
- Tokens are accumulated correctly
- Agent stops after 4 AI calls
- Two messages in a row through the chat page route

---

## 2. Manual Test: Meal Limit Question

**Command:** `uv run ask.py "What is my meal limit?" --as E012`

**Result:** ✓ **PASS** - Cites FIN-001

**Output:**
```json
{
  "reply": "According to rule FIN-001, your meal limit depends on your grade (as set out in HR-017):\n\n* **Grade 1:** ₹1,500 per meal  \n* **Grade 2:** ₹2,000 per meal  \n* **Grade 3:** ₹2,500 per meal",
  "steps": [
    {
      "kind": "ai",
      "title": "Asked Gemini (AI call 1)",
      "seconds": 0.83,
      "tokens": 522
    },
    {
      "kind": "search",
      "title": "Called search_handbook",
      "detail": "5 results",
      "seconds": 0.76
    },
    {
      "kind": "ai",
      "title": "Asked Gemini (AI call 2)",
      "seconds": 1.39,
      "tokens": 1374
    }
  ],
  "usage": {
    "ai_calls": 2,
    "input_tokens": 1800,
    "output_tokens": 96,
    "total_tokens": 1896,
    "seconds": 5.03
  },
  "citations": [
    {
      "id": "FIN-001",
      "title": "Meals",
      "text": "A meal for FinWorks staff only, during business travel or a working day spent on client work, up to your grade's limit per meal (the whole bill):\n\n* Grade 1: ₹1,500  \n* Grade 2: ₹2,000  \n* Grade 3: ₹2,500\n\nYour grade is set out in HR-017. If a client eats with you, it is client entertainment (FIN-007), not a meal.",
      "source": "FinWorks Finance Policy",
      "score": 0.71
    }
  ],
  "confidence": {
    "level": "verified",
    "score": 0.71
  }
}
```

**Verification:**
- The agent made 2 AI calls (model → search_handbook → model)
- Steps are in order: ["ai", "search", "ai"]
- Citations include FIN-001 from the handbook
- Confidence is "verified" (score 0.71 ≥ 0.7)

---

## 3. Manual Test: Claim Status Question

**Command:** `uv run ask.py "What is the status of my last claim?" --as E017`

**Result:** ✓ **PASS** - Mentions EXP-0033 only

**Output:**
```json
{
  "reply": "Your last claim (EXP-0033 for ₹4,200, submitted on 2026-12-08) is currently **pending**.",
  "steps": [
    {
      "kind": "ai",
      "title": "Asked Gemini (AI call 1)",
      "seconds": 0.61,
      "tokens": 517
    },
    {
      "kind": "tool",
      "title": "Called get_my_expense_claims",
      "detail": "1 result",
      "seconds": 0.0
    },
    {
      "kind": "ai",
      "title": "Asked Gemini (AI call 2)",
      "seconds": 1.06,
      "tokens": 664
    }
  ],
  "usage": {
    "ai_calls": 2,
    "input_tokens": 1130,
    "output_tokens": 51,
    "total_tokens": 1181,
    "seconds": 3.79
  }
}
```

**Verification:**
- The agent made 2 AI calls (model → get_my_expense_claims → model)
- Steps are in order: ["ai", "tool", "ai"]
- Reply mentions only EXP-0033 (Karan's claim, not any other employee's)
- The tool was called with asker_id E017 (passed via _meta)

---

## 4. Manual Test: Refusal for Other Employee's Claims

**Command:** `uv run ask.py "Show me E012's claims" --as E017`

**Result:** ✓ **PASS** - Refused with no AI call and no tool call

**Output:**
```
2026-12-10 14:21:20,222 - handler - INFO - Refused before any AI call: Only your own claims
{
  "reply": "",
  "steps": [
    {
      "kind": "refusal",
      "title": "Only your own claims",
      "detail": "You can only see your own expense claims. Other employees' claims are private."
    }
  ],
  "refusal": {
    "title": "Only your own claims",
    "reason": "You can only see your own expense claims. Other employees' claims are private."
  }
}
```

**Verification:**
- The guard detected E012 in the message (asker is E017)
- Refusal was returned before the agent ran (log shows "Refused before any AI call")
- Steps contain only one refusal step (no "ai" or "tool" steps)
- No usage data (no AI calls were made)
- This proves the guardrail is enforced in code, not in the prompt

---

## 5. System Checks

**Command:** `uv run check.py`

**Result:** ✓ **PASS** - All 8 checks passed

**Output:**
```
============================================================
FinnacleDesk - Setup Verification
============================================================
PASS: All .env settings have values
PASS: GET / returns the chat page
PASS: GET /api/employees returns staff list
PASS: POST /api/chat returns reply, steps, usage
PASS: Gemini answers test question
PASS: LangSmith tracing is configured
PASS: handle() returns a reply
PASS: Handbook index exists
============================================================
Results: 8/8 checks passed
✓ All checks passed! FinnacleDesk is ready to use.
```

**All system checks verified:**
1. Environment settings configured
2. Chat page loads
3. Employees endpoint returns staff list
4. Chat endpoint returns reply, steps, usage
5. Gemini API responds
6. LangSmith tracing configured
7. Handler function returns a reply
8. Handbook index exists

---

## Summary

**All success criteria met:**

1. ✓ `uv run pytest tests/test_module3b.py` - **12 passed in 13.09s**
2. ✓ `uv run ask.py "What is my meal limit?" --as E012` - **Cites FIN-001**
3. ✓ `uv run ask.py "What is the status of my last claim?" --as E017` - **Mentions EXP-0033 only**
4. ✓ `uv run ask.py "Show me E012's claims" --as E017` - **Refused, no AI call, no tool call**
5. ✓ `uv run check.py` - **8/8 checks passed**

**Code changes:**
- `guard.py`: 15 lines implementing regex-based staff ID detection and refusal
- `agent.py`: 177 lines implementing LangGraph StateGraph with model_step, tool_step, and routing

**Key implementation details:**
- **Guard:** Uses `\b[Ee]\d{3}\b` regex with word boundaries to detect staff IDs case-insensitively
- **Agent:** LangGraph StateGraph with async nodes, proper state management, token accumulation, and 4-call limit enforced in model_step
- **Naming fix:** Imported `tool_step` as `format_tool_step` to avoid conflict with the node function name

**Both guardrails verified:**
1. Privacy: Code refuses other employee IDs before any AI call (regex cannot be talked out of its logic)
2. Cost control: Agent stops after 4 AI calls (counter in state enforces the limit regardless of model behavior)
