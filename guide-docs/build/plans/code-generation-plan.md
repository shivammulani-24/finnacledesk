# Code Generation Plan - Module 1: The Gemini Call

## Implementation Steps

### Step 1: Create the retry-enabled helper function
- [x] Define `_make_api_call(client, message_text, system_instruction)` helper function inside `call_gemini()`
- [x] This helper calls `client.models.generate_content()` with the correct parameters
- [x] Decorate it with `@retry(stop=stop_after_attempt(3), wait=wait_fixed(1) | wait_fixed(2))`
- [x] The decorator will automatically retry any exception from the API call
- [x] **Why:** Separating the API call into a helper lets us apply the retry decorator cleanly

### Step 2: Set up duration tracking
- [x] At the start of `call_gemini()`, record `start_time = time.time()`
- [x] This captures the moment before any API attempts
- [x] **Why:** We need to measure total time including all retries and waits

### Step 3: Create the Gemini client
- [x] Inside `call_gemini()`, create `client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- [x] **Why:** The client object is needed to make the API call

### Step 4: Call the helper and handle success
- [x] Wrap the helper call in a try-except block
- [x] Call `response = _make_api_call(client, message_text, system_instruction)`
- [x] Extract the reply text: `reply = response.text if hasattr(response, 'text') else ""`
- [x] Extract token counts from `response.usage_metadata` and map them to the return dict keys
- [x] Calculate `duration = time.time() - start_time`
- [x] Return the dict with `reply`, `usage_metadata` dict, and `duration`
- [x] **Why:** This handles the successful case and formats the response correctly

### Step 5: Handle retry exhaustion
- [x] In the except block, catch `Exception` (tenacity wraps retry failures)
- [x] Raise `GeminiAPIError("Failed to reach Gemini after 3 attempts")`
- [x] **Why:** After all retries fail, we convert the error to our custom exception type

### Step 6: Verify the implementation structure
- [x] Confirm the `@traceable` decorator line above `call_gemini()` is unchanged
- [x] Confirm no logging statements that could expose the API key
- [x] Confirm the function signature matches the docstring
- [x] **Why:** These are guardrails that must be preserved

## Code Structure Overview

```
@traceable(...)  # GIVEN - don't touch
def call_gemini(message_text: str, system_instruction: str) -> dict:
    
    @retry(stop=stop_after_attempt(3), wait=...)
    def _make_api_call(client, msg, instruction):
        # Make the actual API call
        return client.models.generate_content(...)
    
    start_time = time.time()
    
    try:
        client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
        response = _make_api_call(client, message_text, system_instruction)
        
        # Extract and format the response
        reply = ...
        tokens = {...}
        duration = time.time() - start_time
        
        return {"reply": reply, "usage_metadata": tokens, "duration": duration}
        
    except Exception:
        raise GeminiAPIError("Failed to reach Gemini after 3 attempts")
```

## Testing Strategy

After each step, we'll verify:
1. After Step 5: Run `uv run pytest tests/test_module1.py` - should pass all tests except live
2. After Step 5: Run `uv run ask.py "What is FinnacleDesk?" --as E012` - should get real response
3. After Step 5: Run `uv run check.py` - should pass all checks

## Notes

- **Tenacity wait strategy:** We need to wait 1 second before attempt 2, and 2 seconds before attempt 3. Tenacity's `wait_fixed(1)` creates a 1-second wait. To get different waits, we may need to use a custom wait function or adjust the strategy. We'll verify this works correctly in testing.

- **Token mapping:** Gemini's `usage_metadata` has `prompt_token_count`, `candidates_token_count`, and `total_token_count`. We map these to `input_tokens`, `output_tokens`, and `total_tokens` respectively.

- **Error handling:** We catch broad `Exception` because tenacity may wrap the original error, and we want to catch all failure cases after retry exhaustion.
