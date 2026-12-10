# Requirements: Module 4 - Claim Decision in Code

## Goal
Implement `decide_claim()` in `claim_rules.py` to decide whether an employee's expense claim is approved, refused, or needs manager review. The decision is made in pure Python code that cannot be manipulated by AI-generated content on receipts, ensuring the system is safe to trust with money.

## Functional Requirements

### FR1: Check meal limit by employee grade (FIN-001)
The function checks if the claim amount is at or under the meal limit for the employee's grade. Grade limits are: Grade 1 = ₹1,500, Grade 2 = ₹2,000, Grade 3 = ₹2,500. A claim at or under the limit passes; a claim over the limit fails. If the employee's grade is empty or not in the rule card, the check fails (conservative: when we don't know the limit, don't approve).

**Test:** `test_exactly_at_the_meal_limit_passes`, `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval`, `test_the_limit_depends_on_the_grade`, `test_no_known_limit_for_the_grade_goes_to_the_manager`

### FR2: Check 30-day deadline (FIN-003)
The function checks if the expense date is at most 30 days old from today. An expense 30 days old passes; 31 days old is refused. Date comparison is done with `datetime.date` objects, never as text strings.

**Test:** `test_thirty_days_old_passes`, `test_thirty_one_days_old_is_refused_by_fin_003`

### FR3: Check for duplicates (FIN-008)
The function checks if the employee has already filed a claim with the same vendor and expense date. Vendor names are compared ignoring capitals, extra spaces, and punctuation: "Cafe  Aroma ", "CAFE AROMA", and "Cafe-Aroma" all match. The function builds a set of normalized (vendor, date) pairs once from `earlier_claims`, so each duplicate check is a single O(1) lookup.

**Test:** `test_a_duplicate_is_refused_by_fin_008`, `test_same_vendor_on_another_day_is_not_a_duplicate`

### FR4: Return decision and audit trail
The function returns a dict with `decision`, `decided_by`, and `checks`:
- `decision`: "approved" if all three rules pass, "refused" if deadline or duplicate fails, "manager_review" if meal limit fails or grade is unknown.
- `decided_by`: "AUTO-001" for approved, "FIN-003" or "FIN-008" for refused (duplicate beats deadline if both fail), "" (empty) for manager_review.
- `checks`: A list of three check dicts, one per rule, in order [FIN-001, FIN-003, FIN-008]. Each check has `rule_id`, `name`, `checked` (human-readable string of what was compared), and `passed` (boolean).

**Test:** `test_a_claim_that_passes_all_three_rules_is_approved`, `test_a_duplicate_wins_over_the_deadline`, `test_each_check_says_what_was_compared`

## Guardrails

### G1: Pure function - no external dependencies
`decide_claim()` makes no AI calls, reads no files, accesses no database, and reads no system clock. All data it needs arrives as function arguments. This isolation means the function cannot be manipulated by prompt injection in receipt text, and it is easy to test with controlled inputs.

**How code enforces it:** The function signature accepts only four arguments (`claim`, `rules`, `earlier_claims`, `today`). No imports of `openai`, `google.generativeai`, file I/O modules, or `datetime.datetime.now()`. Tests pass fixed dates and controlled claim lists, proving the function depends only on its arguments.

**Test:** All tests in `test_module4.py` run without keys, files, or database setup.

### G2: Conservative approval - anything unclear goes to manager review
When the function cannot clearly approve a claim (grade not in the rule card, amount over the limit), it returns "manager_review", never "approved". This prevents the system from auto-approving claims it doesn't understand.

**How code enforces it:** The meal limit check explicitly handles the case where the grade is not in `rules["meal_limit"]` by marking the check as failed. The decision logic only returns "approved" when all three checks pass; any failed check that isn't a hard refusal (deadline or duplicate) results in "manager_review".

**Test:** `test_no_known_limit_for_the_grade_goes_to_the_manager`, `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval`

### G3: Accurate audit trail
Every check records what was compared in plain language, so if a decision is questioned later, a person can see exactly what the code checked and what values it compared. The `checked` field is never empty or vague.

**How code enforces it:** Each check dict includes a `checked` field with a string like "₹2,600 against limit ₹2,500 for grade 3" or "expense date 2026-11-08, 31 days old". Tests verify that `check["checked"]` is truthy.

**Test:** `test_each_check_says_what_was_compared`

## How Requirements Will Be Tested

1. **Unit tests:** `uv run pytest tests/test_module4.py` must pass all 11 tests, covering each rule, edge cases (exactly at limit, 30 vs 31 days), and decision priorities.

2. **Integration test:** Filing a claim through `ask.py` with receipt RC-14 must result in automatic approval (AUTO-001), proving the function integrates correctly with `claim_decision.py`.

3. **Regression:** `uv run pytest` must pass all tests from earlier modules, ensuring this change doesn't break existing functionality.

4. **Code quality:** `uv run check.py` must pass, confirming the code meets the project's style and linting standards.
