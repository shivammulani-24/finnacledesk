# Code Generation Plan: Module 4

## Steps

- [x] **Step 1:** Add helper function `_normalize_vendor(vendor: str) -> str` above `decide_claim()`
  - Remove all punctuation (keep only alphanumeric and spaces)
  - Collapse all whitespace to single spaces with `" ".join(vendor.split())`
  - Convert to uppercase
  - This handles "Cafe  Aroma ", "CAFE AROMA", "Cafe-Aroma" all as "CAFE AROMA"

- [x] **Step 2:** Parse the expense date to a `datetime.date` object
  - Use `date.fromisoformat(claim["expense_date"])` to convert "YYYY-MM-DD" string to date
  - Store in a variable for use in deadline check and duplicate check

- [x] **Step 3:** Build the duplicate detection set
  - Create a set of (normalized_vendor, expense_date) tuples from `earlier_claims`
  - Use set comprehension: `{(_normalize_vendor(c["vendor"]), c["expense_date"]) for c in earlier_claims}`
  - This is built once, so each duplicate check is O(1)

- [x] **Step 4:** Implement FIN-001 meal limit check
  - Get the employee's grade from `claim["grade"]`
  - Look up the limit in `rules["meal_limit"].get(grade)`
  - If grade not in rules, the check fails (conservative: no limit known)
  - Compare `claim["amount"] <= limit`
  - Create check dict with rule_id="FIN-001", name="Meal limit for grade", checked string with amount, limit and grade, passed boolean

- [x] **Step 5:** Implement FIN-003 deadline check
  - Calculate days old: `(today - expense_date).days`
  - Compare against `rules["max_age_days"]`: passes if days <= max_age_days
  - Create check dict with rule_id="FIN-003", name="Submission deadline", checked string with expense date and days old, passed boolean

- [x] **Step 6:** Implement FIN-008 duplicate check
  - Normalize the claim's vendor with `_normalize_vendor(claim["vendor"])`
  - Check if `(normalized_vendor, claim["expense_date"])` is in the duplicate set
  - If in set, it's a duplicate and check fails
  - Create check dict with rule_id="FIN-008", name="Duplicate claim", checked string describing the vendor and date, passed boolean

- [x] **Step 7:** Implement decision logic
  - Collect all three checks into a list: `[fin001_check, fin003_check, fin008_check]`
  - Determine decision and decided_by:
    - If FIN-008 failed (duplicate): decision="refused", decided_by="FIN-008"
    - Else if FIN-003 failed (deadline): decision="refused", decided_by="FIN-003"
    - Else if FIN-001 failed (meal limit): decision="manager_review", decided_by=""
    - Else all passed: decision="approved", decided_by="AUTO-001"
  - Return `{"decision": decision, "decided_by": decided_by, "checks": checks}`

- [x] **Step 8:** Remove the `raise NotImplementedError` line

- [x] **Step 9:** Run `uv run pytest tests/test_module4.py -v` and verify all 11 tests pass

- [x] **Step 10:** Run `uv run pytest` and verify all tests including earlier modules pass

- [x] **Step 11:** Run integration test: `uv run ask.py --receipt receipts/RC-14.png --as E012`, then `uv run ask.py "Yes, file it" --as E012`, verify "Approved automatically (AUTO-001)"

- [x] **Step 12:** Run `uv run check.py` and verify all linting/style checks pass
