# Requirement Verification Questions: Module 4

## Question 1: Check order when multiple rules fail
If a claim fails both FIN-003 (deadline) and FIN-008 (duplicate), which `decided_by` value should be returned?

**Options:**
- A. FIN-003 (deadline checked first)
- B. FIN-008 (duplicate checked first) ← **Recommended**: The docstring says duplicates are checked last, and the test `test_a_duplicate_wins_over_the_deadline` confirms FIN-008 takes priority.
- C. The first one that fails in the order checked
- D. Other (please describe)

**Why:** The docstring lists the rules in order, but duplicates often matter more for audit purposes. The test file has a specific test for this scenario.

[Answer]:


## Question 2: Vendor normalization for duplicates
When comparing vendor names, what level of normalization is needed beyond "ignoring capitals and extra spaces"?

**Options:**
- A. Remove all punctuation and join words ← **Recommended**: Handles "Cafe-Aroma", "Cafe Aroma", "CAFE  AROMA" all as the same vendor.
- B. Only strip leading/trailing spaces and uppercase ("CAFE  AROMA" != "CAFE AROMA")
- C. Use split/join to collapse all whitespace, uppercase, no punctuation removal
- D. Other (please describe)

**Why:** The test shows "Cafe  Aroma " (with extra spaces and trailing space) must match "CAFE AROMA". We need to know if punctuation like hyphens also needs handling.

[Answer]:


## Question 3: Grade with no known limit
When the employee's grade is missing (empty string) or not in the rule card, what should happen?

**Options:**
- A. Manager review (decided_by: "")  ← **Recommended**: Matches "anything not clearly fine goes to manager_review" in the docstring and task rules.
- B. Refuse the claim
- C. Assume the highest limit (Grade 3)
- D. Other (please describe)

**Why:** The test `test_no_known_limit_for_the_grade_goes_to_the_manager` expects manager_review. This is about trust: when we don't know the rule, a person decides.

[Answer]:


## Question 4: Check result detail
What should the "checked" field contain for each check?

**Options:**
- A. Human-readable comparison like "₹2,600 against limit ₹2,500 for grade 3" ← **Recommended**: Makes the audit trail clear.
- B. Just the values compared: "2600, 2500"
- C. A boolean summary: "amount > limit"
- D. Other (please describe)

**Why:** The test `test_each_check_says_what_was_compared` requires `check["checked"]` to be truthy and descriptive. Clear audit trails help when claims are reviewed later.

[Answer]:


## Question 5: Date comparison for the deadline
How should we calculate if an expense is within the 30-day deadline?

**Options:**
- A. (today - expense_date).days <= 30 ← **Recommended**: Matches the docstring "30 days passes, 31 fails" and the tests.
- B. (today - expense_date).days < 30
- C. Check if expense_date is in the last calendar month
- D. Other (please describe)

**Why:** The test shows expense on 2026-11-09 with today 2026-12-09 (30 days) passes, and 2026-11-08 (31 days) fails. This confirms <= 30 is correct.

[Answer]:


## Question 6: Return structure when no rule fails
When all three rules pass, what check structure is returned?

**Options:**
- A. Three checks (FIN-001, FIN-003, FIN-008), all with passed: True ← **Recommended**: The test `test_a_claim_that_passes_all_three_rules_is_approved` checks for exactly three checks with these rule_ids.
- B. Only the checks that failed (empty list if all pass)
- C. All checks plus a summary check
- D. Other (please describe)

**Why:** The test verifies `[c["rule_id"] for c in result["checks"]] == ["FIN-001", "FIN-003", "FIN-008"]` and that all have `passed: True`. Complete audit trail even for approvals.

[Answer]:


## Assumptions

1. **Expense date format**: The claim's `expense_date` arrives as a string in "YYYY-MM-DD" format and needs to be parsed to a `datetime.date` for comparison with `today`.

2. **Earlier claims format**: Each entry in `earlier_claims` has at least `vendor` (string) and `expense_date` (string in "YYYY-MM-DD" format).

3. **Rule card completeness**: The `rules` dict always has the structure `{"meal_limit": {grade: amount, ...}, "max_age_days": int}` as shown in the test file.

4. **Check structure**: Each check is a dict with keys `rule_id`, `name`, `checked`, and `passed`, matching the structure `claim_decision.py` expects.

5. **Decision priorities**: The function checks rules in order (FIN-001, FIN-003, FIN-008) but returns the most severe failure (duplicates win over deadline, deadline wins over meal limit exceedance).
