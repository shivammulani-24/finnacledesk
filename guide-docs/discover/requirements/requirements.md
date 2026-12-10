# Module 3a: Requirements - Expense Claims Tool

## Goal
Add a `get_my_expense_claims` tool to the MCP server that returns an employee's own expense claims as JSON, sorted by submission date (newest first). The tool enforces data privacy by reading the employee ID from the system's request metadata, never from the AI model's arguments.

## Functional Requirements

### FR1: Return Employee's Own Claims Only
The tool returns all expense claims belonging to the employee identified in the request's `_meta.asker_id`. Each claim includes all 8 fields from the CSV: `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount`, `status`, `decided_by`, and `submitted_on`.

**Test:** `test_an_employee_sees_only_their_own_claims` - E017 gets only EXP-0033; `test_claims_come_newest_first` - E012 gets only their two claims.

### FR2: Sort Claims Newest First
Claims are sorted by `submitted_on` date in descending order (most recent submission appears first in the list).

**Test:** `test_claims_come_newest_first` - E012's claims come as EXP-0031 (submitted 2026-12-02) before EXP-0027 (submitted 2026-11-21).

### FR3: Accept No Input Parameters
The tool has no input parameters. The Pydantic input model accepts no fields, preventing the AI model from naming an employee in the tool call arguments.

**Test:** `test_the_tool_takes_no_inputs` - The tool's input schema has no properties.

### FR4: Return Standard Format
Each claim is a JSON object with 8 fields. Dates are strings in YYYY-MM-DD format. Amounts are numbers representing rupees. Empty fields (like `decided_by` for pending claims) are included as empty strings.

**Test:** `test_each_claim_has_the_described_fields` - Checks all 8 fields exist and `expense_date` is formatted as YYYY-MM-DD.

### FR5: Handle Missing Asker
If the request's `_meta` has no `asker_id`, the tool raises an error with a message containing the word "asker" (lowercase).

**Test:** `test_a_call_with_no_asker_is_refused` - Calling without meta returns an error mentioning "asker".

### FR6: Handle Employees with No Claims
If an employee has no claims in the CSV (or the employee ID doesn't exist), the tool returns an empty JSON list `[]`.

**Test:** `test_an_unknown_employee_gets_no_claims` - E999 returns an empty list.

## Guardrails (Security Requirements)

### GR1: Never Accept Employee ID from Model
The tool must have zero input parameters. The employee ID comes exclusively from `ctx.request_context.meta.asker_id`, which the desk's backend sets before calling the tool. The AI model never sees or provides the employee ID.

**Enforcement:** Pydantic model with no fields validates the empty input. The tool function signature has no parameters beyond `ctx: Context`.

**Test:** `test_the_tool_takes_no_inputs` enforces this by checking the tool's schema has no input properties.

### GR2: Isolate Employee Data
The tool filters claims to match only the asker's `employee_id`. An employee cannot retrieve another employee's claims regardless of how the question is phrased, because the tool call has no parameters for the model to manipulate.

**Enforcement:** Python code filters claims where `row["employee_id"] == asker_id` before returning.

**Test:** `test_an_employee_sees_only_their_own_claims` verifies E017 sees only EXP-0033 (not E012's or others' claims).

### GR3: Log Only to stderr
The MCP server communicates over stdout using JSON-RPC. Any output to stdout breaks the protocol. All logging must go to stderr using Python's `logging` module.

**Enforcement:** Use `logger.info()` or `logger.error()` for all messages; never `print()`.

**Test:** Implicit - if the tool prints to stdout, the MCP connection breaks and all tests fail.

## Implementation Notes

- **CSV Loading:** Read `data/expense_claims.csv` using Python's standard `csv.DictReader` on each tool call. The file is small (6 rows), so performance is not a concern.
- **Sorting:** Sort by `submitted_on` in descending order using Python's `sorted()` with `reverse=True`.
- **Date Format:** Pass dates through as strings from the CSV; they're already in YYYY-MM-DD format.
- **Tool Description:** The docstring must explain to the AI model what the tool returns (all 8 fields with their formats), that dates are YYYY-MM-DD, amounts are in rupees, and that it takes no input.
- **Error Handling:** Let file I/O errors (FileNotFoundError) bubble up naturally; the tests assume the CSV exists.

## Out of Scope
- Filtering claims by status (all statuses are returned)
- Validating employee IDs against `employees.csv`
- Caching CSV data in memory
- Adding pagination or limits (all claims are returned)
