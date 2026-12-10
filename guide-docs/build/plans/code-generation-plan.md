# Module 3a: Code Generation Plan

This plan breaks down the implementation into small, verifiable steps. Each checkbox will be ticked as the step is completed in the same turn.

## Step 1: Create the Empty Input Model
- [x] Add `GetMyExpenseClaimsInput` class below the `search_handbook` function
- [x] Inherit from `BaseModel` 
- [x] Add docstring: "The input of get_my_expense_claims: no fields (the tool takes no parameters)."
- [x] Include `pass` or empty body (no fields defined)

**Why:** This enforces that the tool accepts no arguments. The model validates the empty dict `{}` that the AI will pass.

## Step 2: Write the Tool Function Signature
- [x] Add `@mcp.tool()` decorator
- [x] Define function `get_my_expense_claims(ctx: Context) -> str:`
- [x] No parameters beyond `ctx` - the function signature has no way for the model to pass an employee ID

**Why:** The function signature itself is a guardrail. No parameters means no way for the model to inject data.

## Step 3: Write the Tool's Docstring
- [x] Write multi-line docstring explaining what the tool returns
- [x] State it returns "your own expense claims" (not "an employee's claims")
- [x] List all 8 fields: claim_id, employee_id, expense_date, vendor, category, amount, status, decided_by, submitted_on
- [x] Specify date format: "dates are YYYY-MM-DD"
- [x] Specify amount format: "amounts in rupees"
- [x] State "Takes no input" or "No parameters"
- [x] Include example: "Returns a JSON list of claims, newest first"

**Why:** The AI model reads this docstring to decide when to call the tool. Clear description = correct usage.

## Step 4: Get and Validate the Asker
- [x] Call `asker_id = asker_id_from(ctx)` using the existing helper function
- [x] Check if `asker_id` is `None`
- [x] If None, raise `ValueError("Missing asker: cannot retrieve claims without employee ID")`
- [x] Log: `logger.info("get_my_expense_claims called by %s", asker_id)`

**Why:** Security requirement - we must refuse calls where we don't know who is asking.

## Step 5: Load and Parse the CSV
- [x] Import `csv` module at top of file (if not already imported)
- [x] Import `Path` from `pathlib` at top of file
- [x] Open `Path("data/expense_claims.csv")` with `open()` and encoding="utf-8"
- [x] Create `csv.DictReader(file)` to parse CSV into dictionaries
- [x] Convert reader to list: `all_claims = list(reader)`

**Why:** DictReader gives us each row as a dict with column names as keys, making filtering easy.

## Step 6: Filter Claims for the Asker
- [x] Filter: `my_claims = [claim for claim in all_claims if claim["employee_id"] == asker_id]`
- [x] This creates a new list containing only claims where employee_id matches

**Why:** Data isolation - an employee sees only their own claims.

## Step 7: Sort Claims by Submission Date
- [x] Sort: `sorted_claims = sorted(my_claims, key=lambda c: c["submitted_on"], reverse=True)`
- [x] `reverse=True` puts newest (latest date) first

**Why:** Requirement says "newest first" and the test checks this order.

## Step 8: Return JSON
- [x] Return: `json.dumps(sorted_claims, ensure_ascii=False)`
- [x] Use `ensure_ascii=False` to handle any Unicode characters properly

**Why:** MCP tools return strings. JSON format matches what the tests expect.

## Step 9: Run Module Tests
- [x] Execute: `uv run pytest tests/test_module3a.py`
- [x] Verify all 7 tests pass
- [x] Record the output summary line

**Why:** The locked tests are the acceptance criteria.

## Step 10: Run Manual Verification
- [x] Execute: `uv run tools_check.py --as E017`
- [x] Verify output shows only EXP-0033
- [x] Execute: `uv run tools_check.py --as E012`
- [x] Verify output shows EXP-0031 and EXP-0027 in that order
- [x] Record both outputs

**Why:** Manual check confirms the tool works through the actual MCP protocol.

## Step 11: Run System Checks
- [x] Execute: `uv run check.py`
- [x] Verify all checks pass
- [x] Record the results summary

**Why:** Ensures we didn't break existing functionality.

## Notes
- **Logging:** Use `logger.info()` and `logger.error()`, never `print()`
- **Error handling:** Let FileNotFoundError and other CSV errors bubble up naturally
- **Date handling:** Keep dates as strings; don't parse them
- **Empty results:** If no claims match, the filter returns `[]` automatically
