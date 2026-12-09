# Requirements - Module 1: The Gemini Call

## Goal
Implement `call_gemini(message_text, system_instruction)` to send questions to Google's Gemini AI model and return the answer with accurate token counts. The function must retry failed calls to ensure reliability and report the real costs that LangSmith needs for tracking.

## Functional Requirements

### FR1: Make the Gemini API Call
**What:** Call Google's Gemini API using the `genai.Client` with the API key from the `.env` file.

**How:** Create a client with `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`, then call `client.models.generate_content()` with:
- `model=MODEL_NAME` (the constant already defined as "gemini-3.5-flash-lite")
- `contents=message_text` (the user's question)
- `config=types.GenerateContentConfig(system_instruction=system_instruction)` (tells Gemini who it is)

**Test:** Test `test_it_sends_the_question_and_the_instruction` verifies the model name, message text, and system instruction are sent correctly.

### FR2: Return the Answer Text
**What:** Extract Gemini's reply from the response and return it in a dict with the key `"reply"`.

**How:** Read the `text` attribute from the response object. If the response has no text, return an empty string `""`.

**Test:** Test `test_it_returns_the_answer` checks that the reply text is returned correctly.

### FR3: Return Real Token Counts
**What:** Read the actual token counts from Gemini's response and return them in the dict with key `"usage_metadata"`.

**How:** Extract three values from `response.usage_metadata`:
- `prompt_token_count` → returned as `"input_tokens"`
- `candidates_token_count` → returned as `"output_tokens"`
- `total_token_count` → returned as `"total_tokens"`

Never estimate or invent these numbers. LangSmith uses them to calculate the cost of each call.

**Test:** Test `test_it_returns_the_real_token_counts` verifies the token counts match the response's usage_metadata.

### FR4: Return Call Duration
**What:** Measure how long the entire call takes (including all retry attempts and waits) and return it in seconds with key `"duration"`.

**How:** Record the start time before attempting the call, and calculate the difference after getting a successful response or giving up. Use `time.time()` for the measurement.

**Test:** Test `test_it_reports_how_long_the_call_took` checks that duration is a number >= 0.

### FR5: Retry Failed Calls
**What:** When the API call fails, try again automatically. Make at most 3 attempts in total.

**How:** Use tenacity's `@retry` decorator on a helper function that makes the actual API call. Configure it with:
- `stop_after_attempt(3)` - no more than 3 attempts total
- Custom wait strategy: wait 1 second before the 2nd attempt, 2 seconds before the 3rd attempt

Retry any exception that comes from `generate_content()` (network errors, API overload, timeouts, etc.).

**Test:** Test `test_a_failure_is_retried` verifies that one failure is followed by a successful retry (2 calls total).

### FR6: Raise Error After All Retries Fail
**What:** If all 3 attempts fail, raise `GeminiAPIError` with a short message.

**How:** After tenacity exhausts all retries, catch the final exception and raise `GeminiAPIError("Failed to reach Gemini after 3 attempts")`. The handler will turn this into a friendly message for the user.

**Test:** Test `test_it_gives_up_after_three_attempts` verifies exactly 3 attempts are made before raising GeminiAPIError.

## Guardrails

### G1: Never Expose the API Key
**What must never happen:** The Gemini API key must never be printed to the console, written to any file, or logged.

**How code enforces it:** 
- Read the key only with `os.getenv("GEMINI_API_KEY")` and pass it directly to the client
- No logging statements in `call_gemini()` that could print the key
- The finish check `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` will catch any accidentally committed keys

**Test:** Manual verification at Finish stage - the key check command finds nothing in staged files.

### G2: Never Invent Token Counts
**What must never happen:** Token counts must never be estimated, calculated, or made up. They must come from Gemini's response.

**How code enforces it:**
- Read counts directly from `response.usage_metadata` attributes
- No fallback values or estimates if usage_metadata is missing (let it fail naturally)
- Tests verify the returned counts match the response's actual values

**Test:** Test `test_it_returns_the_real_token_counts` includes an assertion message that explicitly says "never make them up."

### G3: Keep the @traceable Decorator Intact
**What must never happen:** The `@traceable` line must stay exactly as given, so LangSmith can record each call with its tokens and cost.

**How code enforces it:**
- Don't modify, move, or remove the `@traceable(...)` line
- Return the dict with the exact structure LangSmith expects (`usage_metadata` with the three token keys)

**Test:** Visual inspection during code review and all tests passing confirms the decorator works correctly.

## Summary
The `call_gemini()` function acts as a reliable bridge to Gemini: it sends the question, retries when things go wrong (up to 3 times with waits of 1s and 2s), and returns the answer with accurate token counts that LangSmith needs. The key stays safely in `.env`, and token counts are never invented.
