# Module 2 Test Report

## Test Results Summary

All tests passed successfully. Module 2 RAG implementation is complete and working correctly.

### 1. Unit Tests (pytest)
```
============================= test session starts =============================
platform win32 -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0
rootdir: C:\Users\shivam\Workspaces\FinnacleDesk
configfile: pyproject.toml
plugins: anyio-4.16.0, langsmith-0.15.1
collecting ... collected 7 items                                                              
tests\test_module2.py ......s                                            [100%]
======================== 6 passed, 1 skipped in 1.27s =========================
```

**Result:** ✓ All 6 non-live tests passed, 1 live test skipped (as expected)

### 2. Index Building
```
2026-12-09 16:44:08,167 - __main__ - INFO - ============================================================
2026-12-09 16:44:08,167 - __main__ - INFO - ✓ Index building complete!
2026-12-09 16:44:08,167 - __main__ - INFO -   - Handbook: handbook\finance-policy.md
2026-12-09 16:44:08,167 - __main__ - INFO -   - Index: chroma_data/
2026-12-09 16:44:08,167 - __main__ - INFO -   - Rules indexed: 12
2026-12-09 16:44:08,167 - __main__ - INFO - ============================================================
```

**Result:** ✓ Rules indexed: 12 (success criterion met)

### 3. Integration Test: Meal Limit Question
Command: `uv run ask.py "What is my meal limit?" --as E012`

**Citations returned:**
```json
"citations": [
  {
    "id": "FIN-001",
    "title": "Meals",
    "text": "A meal for FinWorks staff only, during business travel or a working day spent on client work, up to your grade's limit per meal (the whole bill):\n\n* Grade 1: ₹1,500  \n* Grade 2: ₹2,000  \n* Grade 3: ₹2,500\n\nYour grade is set out in HR-017. If a client eats with you, it is client entertainment (FIN-007), not a meal.",
    "source": "FinWorks Finance Policy",
    "score": 0.72
  }
]
```

**Confidence:**
```json
"confidence": {
  "level": "verified",
  "score": 0.72
}
```

**Result:** ✓ FIN-001 cited correctly, no hallucinated rules (success criterion met)

### 4. Integration Test: Hallucinated Rule FIN-099
Command: `uv run ask.py "What does rule FIN-099 say?" --as E012`

**Reply:** "The handbook passages provided do not cover rule FIN-099. Please ask the Finance team."

**Citations:** None (no "citations" field in response)

**Confidence:**
```json
"confidence": {
  "level": "unsure",
  "score": 0.75,
  "note": "The answer cites no handbook rule."
}
```

**Result:** ✓ No citation for FIN-099, correctly filtered out (success criterion met)

### 5. Code Quality Checks
Command: `uv run check.py`

```
============================================================
Results: 8/8 checks passed
✓ All checks passed! FinnacleDesk is ready to use.
```

**Result:** ✓ All checks passed (success criterion met)

## Summary

All 5 success criteria are met:

1. ✓ `uv run pytest tests/test_module2.py` passes (6 passed, 1 skipped)
2. ✓ `uv run build_index.py` ends with "Rules indexed: 12"
3. ✓ `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001
4. ✓ `uv run ask.py "What does rule FIN-099 say?" --as E012` shows no citation for FIN-099
5. ✓ `uv run check.py` passes every line (8/8 checks)

## How the Implementation Works

**split_into_rules():** Finds all rule headings with regex, extracts the text between consecutive headings, and builds dictionaries with rule_id, title, text, and full_content for each of the 12 rules.

**search():** Converts the question to a vector, queries Chroma for the 5 nearest passages, and returns them with scores calculated as 1 - cosine_distance, clamped to [0, 1].

**found_rule_ids():** Finds all rule IDs mentioned in Gemini's reply, filters to keep only IDs that were in the search results, and returns them in first-mention order without duplicates. This prevents hallucinated rule IDs like FIN-099 from appearing as sources.
