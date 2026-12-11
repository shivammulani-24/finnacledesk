# Module 5: Execution Plan

## Files to change

### 1. `links.py` (modify)
Add imports and implement the four functions:
- Add `import hmac`, `import hashlib`, and `import re` at the top
- Implement `sign()`: compute HMAC-SHA256 and return as 64-char hex string
- Implement `make_token()`: join the three parts with dots, sign them, append the signature
- Implement `check_token()`: validate form, format, signature (with timing-safe comparison), and expiry
- Implement `record_decision()`: one guarded UPDATE with WHERE clause checking status, return True/False based on rowcount

**Order of implementation:** sign() first (simplest), then make_token() (uses sign), then check_token() (uses sign), then record_decision() (independent, database operation).

## Tests to run

### 1. Module 5 tests
Run `uv run pytest tests/test_module5.py -v` to verify:
- Signature generation is correct HMAC-SHA256
- Good tokens are accepted
- Modified tokens are rejected
- Expired tokens are detected
- First click records, second click does nothing

### 2. All tests
Run `uv run pytest` to ensure earlier modules still work.

### 3. Terminal commands
- `uv run approvals.py list` - should show waiting claim(s) with links
- `uv run approvals.py decide "<approve_link>"` - should record the decision
- Run the same decide command again - should report already recorded

### 4. Code quality
Run `uv run check.py` to verify code style and quality.

## What I will NOT do

- I will not modify `approvals.py`, `approval_pages.py`, or `tests/test_module5.py` (they are given and locked)
- I will not add logging, print statements, or error messages to the functions
- I will not add try-except blocks (the functions should raise exceptions if something goes wrong)
- I will not commit the secret key or print it in test output
- I will not add extra validation beyond what the requirements specify
- I will not add commit() calls to `record_decision()` (transaction management stays with the caller)
- I will not test through the web interface (the success criteria use terminal commands only)

## Implementation notes

**Signature comparison:** Use `hmac.compare_digest()` for constant-time comparison to prevent timing attacks. This is not just best practice; the rules require it.

**Token validation order:** Check form and format first, then signature, then expiry. This ensures we reject garbage immediately and prevents processing of malformed tokens.

**Race condition handling:** The guarded UPDATE with `WHERE status = 'manager_review'` ensures only one click can change the status. SQLite row locking means simultaneous UPDATEs are serialized, so checking rowcount after execution definitively tells us if this click was first.

**Regex pattern:** Use `^EXP-\d+$` for claim_id, `^(approve|reject)$` for decision, `^\d{1,12}$` for expiry, and `^[0-9a-f]{64}$` for signature. These exact patterns match what the tests and approvals.py expect.
