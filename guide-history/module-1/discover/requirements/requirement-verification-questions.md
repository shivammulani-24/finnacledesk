# Requirements Verification Questions - Module 1

## Question 1: Response Text Handling
When Gemini's response has no text (empty answer), what should `call_gemini()` return in the "reply" field?

**Options:**
- A. Return an empty string `""`
- B. Return `None`
- C. Raise a `GeminiAPIError`
- D. Other (please describe)

**Recommended:** A
**Reason:** The docstring says "the answer's text ("" if there is none)", and `handler.py` expects a string.

**[Answer]:** A

---

## Question 2: Retry Scope
Which errors should trigger a retry attempt?

**Options:**
- A. All exceptions from `generate_content()` (network errors, API errors, timeouts, etc.)
- B. Only HTTP 503 (service overloaded) and 429 (rate limit) errors
- C. Only `RuntimeError` exceptions
- D. Other (please describe)

**Recommended:** A
**Reason:** The tests show `RuntimeError` being retried, and real API calls can fail for many reasons (network issues, transient errors). Being generous with retries helps reliability.

**[Answer]:** Any error from the call. Make at most 3 attempts in all, waiting 1 second and then 2 seconds between them

---

## Question 3: Duration Measurement
Should the `duration` field measure only the successful call's time, or the total time including all retry attempts?

**Options:**
- A. Only the final successful call
- B. Total time including all retry attempts and waits
- C. Either is acceptable
- D. Other (please describe)

**Recommended:** B
**Reason:** The docstring says "the seconds the call took, including any retries", and knowing the total time helps track real user experience.

**[Answer]:** B

---

## Question 4: GeminiAPIError Message
When all 3 retry attempts fail, what message should the `GeminiAPIError` contain?

**Options:**
- A. A generic message like "Failed to reach Gemini after 3 attempts"
- B. The last exception's message from Gemini
- C. A detailed message listing all attempts and errors
- D. Other (please describe)

**Recommended:** A
**Reason:** The rule says "raise GeminiAPIError with a short message", and `handler.py` will turn it into a friendly user message anyway.

**[Answer]:** A short message such as 'Failed to reach Gemini after 3 attempts'; handler.py turns it into the friendly reply. Nothing logs the key or the settings

---

## Question 5: Tenacity Configuration
Should the retry decorator be applied to a helper function inside `call_gemini()`, or should we use tenacity's `Retrying` object manually?

**Options:**
- A. Use `@retry` decorator on a helper function that makes the actual API call
- B. Use `Retrying(...)` object manually in a for loop
- C. Either approach is fine
- D. Other (please describe)

**Recommended:** A
**Reason:** The `@retry` decorator is cleaner and easier to understand, which fits the learning context. The docstring mentions using tenacity for the retry behavior.

**[Answer]:** A

---

## Question 6: Empty Message Handling
Should `call_gemini()` validate that `message_text` is not empty, or trust that the caller (handler.py) has already checked?

**Options:**
- A. Trust the caller - `handler.py` already checks for empty messages
- B. Add validation in `call_gemini()` and raise an exception if empty
- C. Add validation but return an error dict instead of raising
- D. Other (please describe)

**Recommended:** A
**Reason:** `handler.py` already validates empty messages, and `call_gemini()` is focused on making the API call. Keeping responsibilities separate makes the code clearer.

**[Answer]:** A

---

## What if usage_metadata is missing from the response? 
Suggested answer: "Don't handle it specially. Read the token counts from usage_metadata, mapped as in the answer about token names."

## Should each retry be logged? 
Suggested answer: "No extra logging. The @traceable line already traces each call, and nothing logs the key or the settings.


## Assumptions

Based on the given files and rules, I am making these assumptions:

1. **API Key Presence:** The `.env` file has `GEMINI_API_KEY` set (verified by `check.py`), so we don't need to validate it in `call_gemini()`.

2. **LangSmith Integration:** The `@traceable` decorator automatically reads the `usage_metadata` from our returned dict, so we just need to include it with the correct field names (`input_tokens`, `output_tokens`, `total_tokens`).

3. **Model Name:** `MODEL_NAME = "gemini-3.5-flash-lite"` is correct and doesn't need verification.

4. **Library Versions:** The versions in `pyproject.toml` (`google-genai`, `langsmith`, `tenacity`) are correct as given.

5. **Response Structure:** Gemini's response always has a `usage_metadata` attribute with the three token count fields, even if the call succeeds but returns no text.

Please review and fill in your answers in the `[Answer]:` lines above.
