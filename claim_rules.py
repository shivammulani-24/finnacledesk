"""Module 4: the claim decision, in plain Python. No AI call, no files, no database.

claim_decision.py (given) gathers everything this function needs and calls it.
"""

from datetime import date


def _normalize_vendor(vendor: str) -> str:
    """Normalize vendor name for duplicate detection: remove punctuation, collapse whitespace, uppercase."""
    # Remove all punctuation, keep only alphanumeric and spaces
    normalized = "".join(c if c.isalnum() or c.isspace() else " " for c in vendor)
    # Collapse all whitespace to single spaces and convert to uppercase
    return " ".join(normalized.split()).upper()


def decide_claim(claim: dict, rules: dict, earlier_claims: list[dict], today: date) -> dict:
    """Decide one confirmed claim with three rules.

    claim: employee_id, grade (a text such as "3", or "" if unknown), vendor,
           expense_date (YYYY-MM-DD), amount (rupees, a number).
    rules: {"meal_limit": {"1": 1500.0, "2": 2000.0, "3": 2500.0}, "max_age_days": 30}
    earlier_claims: this employee's claims already on file, each with vendor and expense_date.
    today: the course's business date.

    The three rules, in this order:
    - FIN-001 meal limit: amount at or under the limit for the employee's grade passes.
    - FIN-003 deadline: an expense at most max_age_days old passes (30 days passes, 31 fails).
    - FIN-008 duplicate: refused if an earlier claim has the same vendor and date. Vendors match
      ignoring capitals and extra spaces ("Cafe  Aroma" is "CAFE AROMA"). Build a set of
      (vendor, date) pairs from earlier_claims, so each check is one lookup.

    Return {"decision": ..., "decided_by": ..., "checks": [...]}:
    - "refused" with decided_by "FIN-008" if a duplicate, else "FIN-003" if past the deadline;
    - "approved" with decided_by "AUTO-001" only if all three rules pass;
    - otherwise "manager_review" with decided_by "" (for example over the meal limit, or no
      limit known for the grade): anything not clearly fine goes to a person, never to approval.
    Each check is {"rule_id": ..., "name": ..., "checked": "<what was compared>", "passed": True/False}.
    """
    # Step 2: Parse the expense date to a date object
    expense_date = date.fromisoformat(claim["expense_date"])
    
    # Step 3: Build the duplicate detection set
    duplicate_set = {(_normalize_vendor(c["vendor"]), c["expense_date"]) for c in earlier_claims}
    
    # Step 4: FIN-001 meal limit check
    grade = claim["grade"]
    limit = rules["meal_limit"].get(grade)
    amount = claim["amount"]
    
    if limit is not None:
        fin001_passed = amount <= limit
        fin001_checked = f"₹{amount:,.2f} against limit ₹{limit:,.2f} for grade {grade}".replace(".00", "")
    else:
        fin001_passed = False
        fin001_checked = f"grade '{grade}' not found in meal limits"
    
    fin001_check = {
        "rule_id": "FIN-001",
        "name": "Meal limit for grade",
        "checked": fin001_checked,
        "passed": fin001_passed
    }
    
    # Step 5: FIN-003 deadline check
    days_old = (today - expense_date).days
    max_age_days = rules["max_age_days"]
    fin003_passed = days_old <= max_age_days
    fin003_checked = f"expense date {claim['expense_date']}, {days_old} days old (limit: {max_age_days} days)"
    
    fin003_check = {
        "rule_id": "FIN-003",
        "name": "Submission deadline",
        "checked": fin003_checked,
        "passed": fin003_passed
    }
    
    # Step 6: FIN-008 duplicate check
    normalized_vendor = _normalize_vendor(claim["vendor"])
    is_duplicate = (normalized_vendor, claim["expense_date"]) in duplicate_set
    fin008_passed = not is_duplicate
    fin008_checked = f"vendor '{claim['vendor']}' on {claim['expense_date']}" + (" matches an earlier claim" if is_duplicate else " is not a duplicate")
    
    fin008_check = {
        "rule_id": "FIN-008",
        "name": "Duplicate claim",
        "checked": fin008_checked,
        "passed": fin008_passed
    }
    
    # Step 7: Decision logic
    checks = [fin001_check, fin003_check, fin008_check]
    
    if not fin008_passed:
        # Duplicate takes priority
        decision = "refused"
        decided_by = "FIN-008"
    elif not fin003_passed:
        # Deadline failure
        decision = "refused"
        decided_by = "FIN-003"
    elif not fin001_passed:
        # Meal limit failure or unknown grade
        decision = "manager_review"
        decided_by = ""
    else:
        # All three rules pass
        decision = "approved"
        decided_by = "AUTO-001"
    
    return {"decision": decision, "decided_by": decided_by, "checks": checks}
