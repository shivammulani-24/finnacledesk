# Module 3a: Requirements Verification Questions

## Questions

### 1. How should the tool handle employees with no claims?
The tests show `claims_for("E999")` (an unknown employee) returns an empty list. Should the tool return an empty list for valid employees who have no claims yet?

**Options:**
A. Return an empty JSON list `[]` for both unknown employees and employees with no claims
B. Return different responses: empty list for employees with no claims, error for unknown employees
C. Return `null` for employees with no claims
D. Other (please describe)

**Recommended:** A - Return an empty JSON list for any employee (known or unknown) who has no claims. This is simpler, matches the test expectation, and doesn't require the tool to validate employee IDs against the employee database.

[Answer]:

---

### 2. What error message should appear when there's no asker_id in the request?
The test expects an error that mentions "asker" in lowercase.

**Options:**
A. "No asker_id provided in request metadata"
B. "Missing asker: cannot retrieve claims without employee ID"
C. "asker_id is required"
D. Other (please describe)

**Recommended:** B - Clear and explains why the asker is needed, using natural language that fits the test's check for "asker" in the message.

[Answer]:

---

### 3. Should the tool filter out any claim statuses or return all claims?
The data shows claims can have status "approved" or "pending".

**Options:**
A. Return all claims regardless of status
B. Return only "pending" claims
C. Return only "approved" claims
D. Other (please describe)

**Recommended:** A - Return all claims. The tests don't filter by status, and an employee should see their complete claim history.

[Answer]:

---

### 4. How should the CSV be loaded?
The tool needs to read `data/expense_claims.csv` on each call.

**Options:**
A. Load the CSV file fresh on every tool call using Python's csv module
B. Load it once when the server starts and cache it in memory
C. Use pandas to read the CSV
D. Other (please describe)

**Recommended:** A - Load fresh each time using Python's standard `csv` module. This keeps the tool simple, doesn't require pandas (not in dependencies for this), and ensures fresh data. The file is small (6 claims) so performance isn't a concern.

[Answer]:

---

### 5. Should the tool validate that the CSV file exists?
What if `data/expense_claims.csv` is missing or unreadable?

**Options:**
A. Let Python's file operations raise their natural errors (FileNotFoundError, etc.)
B. Catch file errors and raise a custom error message
C. Return an empty list if the file is missing
D. Other (please describe)

**Recommended:** A - Let natural errors bubble up. This is a development/learning environment, and clear system errors help debugging. The tests assume the file exists.

[Answer]:

---

### 6. What CSV date format should we expect and how should we output dates?
The requirement says output dates as YYYY-MM-DD. The CSV has dates like "2026-12-07".

**Options:**
A. Read dates as strings from CSV and pass them through unchanged (they're already YYYY-MM-DD)
B. Parse dates to Python datetime objects, then format them back to YYYY-MM-DD
C. Validate date format and raise an error if malformed
D. Other (please describe)

**Recommended:** A - Pass dates through as strings. The CSV already has the correct format, and the tests check for exact string matching. No need to parse and reformat.

[Answer]:

---

## Assumptions

1. **Path to CSV file:** The expense claims CSV is at `data/expense_claims.csv` relative to the project root (where the MCP server runs with `cwd=str(PROJECT_FOLDER)`).

2. **CSV structure:** The CSV has these exact column names as shown in the test data: `claim_id, employee_id, expense_date, vendor, category, amount, status, decided_by, submitted_on`.

3. **Sorting key:** "Newest first" means sorting by `submitted_on` date in descending order (most recent submission first), not by `expense_date`. The test for E012 expects claims in order EXP-0031 (submitted 2026-12-02), then EXP-0027 (submitted 2026-11-21), confirming this.

4. **Amount format:** Amounts in the CSV are already numbers (integers), and we return them as-is. The description will state "amounts in rupees" but won't add currency symbols or formatting.

5. **Empty string handling:** The CSV has empty `decided_by` for pending claims. We'll include this field as an empty string in the JSON output.

6. **No authentication beyond asker_id:** The tool trusts that `asker_id` in the request metadata is correct - it doesn't validate credentials or check if the employee exists. The desk's authentication layer handles that before calling tools.

7. **JSON output structure:** Return a list of dictionaries, one per claim, with all 8 CSV fields included as separate JSON keys.
