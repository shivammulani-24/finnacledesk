# Module 5: Code Generation Plan

## Step 1: Add import statements
- [x] Add `import hmac` at the top of links.py
- [x] Add `import hashlib` on the next line
- [x] Add `import re` on the next line
- [x] Verify imports are in alphabetical order after the docstring

## Step 2: Implement sign() function
- [x] Remove the `raise NotImplementedError` line
- [x] Encode the payload string to UTF-8 bytes: `payload.encode('utf-8')`
- [x] Create HMAC using `hmac.new(key, payload_bytes, hashlib.sha256)`
- [x] Get the digest as hex: `.hexdigest()` returns lowercase hex string
- [x] Return the hex digest (automatically 64 characters for SHA256)

## Step 3: Implement make_token() function
- [x] Remove the `raise NotImplementedError` line
- [x] Build the payload: `f"{claim_id}.{decision}.{expires_at}"`
- [x] Call `sign(payload, key)` to get the signature
- [x] Return `f"{payload}.{signature}"` (payload + dot + signature)

## Step 4: Implement check_token() function - Part A: Setup and form check
- [x] Remove the `raise NotImplementedError` line
- [x] Split the token by dots: `parts = token.split('.')`
- [x] Check if exactly 4 parts exist: `if len(parts) != 4: return ("invalid", "", "")`
- [x] Unpack the parts: `claim_id, decision, expires_at_str, provided_signature = parts`

## Step 5: Implement check_token() function - Part B: Format validation
- [x] Create regex pattern for claim_id: `if not re.fullmatch(r'EXP-\d+', claim_id): return ("invalid", "", "")`
- [x] Check decision: `if decision not in ('approve', 'reject'): return ("invalid", "", "")`
- [x] Check expiry format: `if not re.fullmatch(r'\d{1,12}', expires_at_str): return ("invalid", "", "")`
- [x] Check signature format: `if not re.fullmatch(r'[0-9a-f]{64}', provided_signature): return ("invalid", "", "")`

## Step 6: Implement check_token() function - Part C: Signature verification
- [x] Build the payload from first three parts: `payload = f"{claim_id}.{decision}.{expires_at_str}"`
- [x] Compute expected signature: `expected_signature = sign(payload, key)`
- [x] Compare using constant-time function: `if not hmac.compare_digest(provided_signature, expected_signature): return ("invalid", "", "")`

## Step 7: Implement check_token() function - Part D: Expiry check
- [x] Convert expiry string to int: `expires_at = int(expires_at_str)`
- [x] Check if expired: `if now >= expires_at: return ("expired", claim_id, decision)`
- [x] Return success: `return ("ok", claim_id, decision)`

## Step 8: Implement record_decision() function
- [x] Remove the `raise NotImplementedError` line
- [x] Execute the guarded UPDATE: `cursor = conn.execute("UPDATE claims SET status = ?, decided_by = ? WHERE claim_id = ? AND status = ?", (new_status, "manager", claim_id, "manager_review"))`
- [x] Check the row count: `return cursor.rowcount == 1`
- [x] Verify no commit() call is present in this function

## Step 9: Run Module 5 tests
- [x] Run `uv run pytest tests/test_module5.py -v`
- [x] Verify all tests pass
- [x] Quote the summary line showing number of tests passed

## Step 10: Run all tests
- [x] Run `uv run pytest`
- [x] Verify all earlier module tests still pass
- [x] Quote the summary line

## Step 11: Run code quality check
- [x] Run `uv run check.py`
- [x] Verify all checks pass
- [x] Fix any issues found

## Step 12: Test with terminal commands (requires a waiting claim)
- [x] Run `uv run approvals.py list` to check for waiting claims
- [x] If no claims waiting, file RC-10: `uv run ask.py --receipt receipts/RC-10.png --as E013` and confirm
- [x] Copy an Approve link from the list output
- [x] Run `uv run approvals.py decide "<approve_link>"` and verify "Decision recorded: approved"
- [x] Run the same command again and verify "Decision already recorded"

## Verification checklist
- [x] `hmac.compare_digest()` is used for signature comparison (never `==`)
- [x] `record_decision()` uses one UPDATE with WHERE clause including `status = 'manager_review'`
- [x] `record_decision()` has no `commit()` call
- [x] No print, log, or display of the secret key anywhere in links.py
