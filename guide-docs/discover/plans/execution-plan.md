# Execution Plan: Module 4

## Files to Change

### 1. `claim_rules.py` (modify)
Fill in the `decide_claim()` function body. This is the only application code change. The function signature and docstring stay as given.

**What will be added:**
- Helper function to normalize vendor names (remove punctuation, collapse whitespace, uppercase)
- Build a set of (normalized_vendor, date) tuples from `earlier_claims` for O(1) duplicate lookup
- Parse the expense_date string to a `datetime.date` object
- Three rule checks in order: FIN-001 (meal limit), FIN-003 (deadline), FIN-008 (duplicate)
- Decision logic that returns the appropriate decision, decided_by, and checks list
- Descriptive "checked" strings for each check's audit trail

## Tests to Write

No new test files. The locked tests in `tests/test_module4.py` define the behavior and will verify the implementation. If time permits after the main work is done, an optional additional test file could verify edge cases like:
- Vendor names with various punctuation: "Café-Aroma", "CAFÉ AROMA!", "cafe aroma?"
- Multiple earlier claims from different vendors
- Empty earlier_claims list (no duplicates possible)

However, the module's scope is to pass the given tests only.

## Tests to Run

1. **`uv run pytest tests/test_module4.py -v`** - All 11 tests for decide_claim must pass
2. **`uv run pytest`** - All tests including earlier modules must still pass (regression check)
3. **`uv run ask.py --receipt receipts/RC-14.png --as E012`** then **`uv run ask.py "Yes, file it" --as E012`** - Integration test through the chat flow, must show "Approved automatically (AUTO-001)"
4. **`uv run check.py`** - Linting and style checks must pass

## What Will Not Be Done

- No changes to `claim_decision.py`, `tests/test_module4.py`, or any other given files
- No new command-line tools or APIs
- No changes to the desk's guardrails (AUTO-001 checks in `claim_decision.py`) - those are already implemented
- No optimization beyond the required set-based duplicate lookup
- No configuration files or additional data files

This is a focused implementation: one function in one file, tested by the locked tests.
