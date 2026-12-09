# Execution Plan - Module 1: The Gemini Call

## Files to Change

### 1. `gemini_client.py` (MODIFY)
**What:** Fill in the body of `call_gemini(message_text, system_instruction)`.

**Why:** This is the only application code that needs to change. The imports, constants, error class, and `@traceable` decorator are already in place.

**Changes:**
- Create a helper function decorated with `@retry` that makes the actual API call to Gemini
- Implement the main `call_gemini()` function that measures duration, calls the helper, and formats the return dict
- Handle the case where all retries fail by raising `GeminiAPIError`

**Lines affected:** Approximately lines 29-47 (the function body, replacing the `raise NotImplementedError`).

## Tests to Write

No new test files are needed. The existing `tests/test_module1.py` has 7 tests that cover:
- Returning the answer text
- Returning real token counts (not invented)
- Sending the question and system instruction correctly
- Reporting call duration
- Retrying after one failure
- Giving up after 3 failures
- Live Gemini call (runs only with `RUN_LIVE=1`)

These tests use a `FakeClient` that simulates Gemini's behavior, so they don't need an API key.

## Tests to Run

After implementing the code:

1. **Unit tests:** `uv run pytest tests/test_module1.py`
   - Expected: All tests pass except the `@pytest.mark.live` test (which is skipped)
   - This verifies the retry logic, token count extraction, and error handling

2. **CLI test:** `uv run ask.py "What is FinnacleDesk?" --as E012`
   - Expected: JSON output with a reply, steps, and usage showing real token counts > 0
   - This tests the full integration with the real Gemini API

3. **Full validation:** `uv run check.py`
   - Expected: All 7 checks PASS
   - This verifies the entire FinnacleDesk setup including endpoints and API connectivity

4. **Chat endpoint test:** Manual or via `check.py` - POST to `/api/chat` with test message
   - Expected: Response with reply, steps, and usage
   - This confirms the web interface integration works

## What We Will NOT Do

1. **Not changing given files:** `handler.py`, `main.py`, `ask.py`, `check.py`, `ui/`, and `tests/test_module1.py` stay as they are.

2. **Not adding logging:** The `@traceable` decorator already sends data to LangSmith. No extra logging for retries or API calls.

3. **Not validating inputs:** `handler.py` already checks for empty messages. We trust the caller.

4. **Not handling missing usage_metadata specially:** If Gemini's response doesn't have token counts, we let it fail naturally (which would be unusual).

5. **Not changing library versions:** The versions in `pyproject.toml` stay as given.

6. **Not modifying the @traceable decorator:** It stays exactly as written to ensure LangSmith integration works.

## Implementation Order

1. First: Create the helper function that makes the Gemini API call (without retry logic)
2. Second: Add the `@retry` decorator to the helper with the correct wait strategy
3. Third: Implement `call_gemini()` to measure time, call the helper, and format the response
4. Fourth: Add error handling to catch all retry failures and raise `GeminiAPIError`
5. Fifth: Run all tests to verify correctness

This order lets us build from the core API call outward, adding reliability (retries) and observability (timing) in layers.
