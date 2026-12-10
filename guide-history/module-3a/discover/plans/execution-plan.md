# Module 3a: Execution Plan

## Overview
Add the `get_my_expense_claims` tool to the existing MCP server in `finnacle_mcp_server/server.py`. This is a single-file change following the pattern already established by the `search_handbook` tool.

## Files to Change

### 1. `finnacle_mcp_server/server.py`
**Location:** Add the tool below the comment "# Module 3a: add the get_my_expense_claims tool below this line."

**What to add:**
1. **Empty input model class** - A Pydantic `BaseModel` with no fields to enforce zero parameters
2. **Tool function** - A function decorated with `@mcp.tool()` that:
   - Reads `asker_id` from `ctx.request_context.meta` using `getattr()`
   - Raises an error if `asker_id` is missing
   - Loads `data/expense_claims.csv` using Python's `csv.DictReader`
   - Filters claims where `employee_id` matches `asker_id`
   - Sorts filtered claims by `submitted_on` descending
   - Returns the claims as a JSON string

**Pattern to follow:** The existing `search_handbook` tool shows:
- How to define a Pydantic input model
- How to read `asker_id` using the `asker_id_from(ctx)` helper
- How to log using `logger.info()`
- How to return JSON using `json.dumps()`

**Lines of code:** Approximately 40 lines (10-line input model, 30-line tool function)

## Tests to Run

### Module-specific tests
`uv run pytest tests/test_module3a.py` - All 7 tests in the locked test file must pass:
- Tool exists in MCP server
- Returns only own claims (E017 → EXP-0033)
- Returns claims newest first (E012 → EXP-0031, EXP-0027 in that order)
- Each claim has all 8 fields
- Tool accepts no inputs
- Rejects calls with no asker
- Returns empty list for unknown employees

### Manual verification
- `uv run tools_check.py --as E017` - Should list only EXP-0033
- `uv run tools_check.py --as E012` - Should list EXP-0031 and EXP-0027
- `uv run tools_check.py --as E999` - Should list nothing (empty array)

### System checks
`uv run check.py` - All existing system checks must still pass (the new tool doesn't break the desk)

## What We Will NOT Do

- **No changes to `mcp_runtime.py`** - Already passes `asker_id` correctly in `_meta`
- **No changes to `handler.py`** - Part 3b (later module) adds the agent that decides when to call this tool
- **No changes to test files** - `tests/test_module3a.py` is locked; if we add extra tests, they go in a new file
- **No changes to data files** - `data/expense_claims.csv` and `data/employees.csv` are given
- **No validation against employees.csv** - The tool doesn't check if employee ID exists in the employee list
- **No caching** - Load CSV fresh on each call (simple and correct for this learning module)
- **No filtering by claim status** - Return all claims (approved, pending, rejected, etc.)
- **No pagination** - Return all matching claims in one response

## Order of Work

1. Write the empty Pydantic input model class
2. Write the tool function with proper docstring for the AI model
3. Run the tests and verify output
4. Run system checks

## Estimated Effort
Small change: one file, one function, following an existing pattern. Should take one development iteration.
