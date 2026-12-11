# Module 5: Requirements

## Goal
Implement four functions in `links.py` that enable signed approval links for manager decisions with "first click wins" logic. Each link carries an HMAC-SHA256 signature that prevents forgery, and the database ensures only the first decision is recorded even if multiple clicks arrive simultaneously.

## Functional Requirements

### FR1: Generate HMAC-SHA256 signatures
**Function:** `sign(payload: str, key: bytes) -> str`

The function computes an HMAC-SHA256 signature over the payload string using the provided key, and returns it as 64 lowercase hexadecimal characters.

- Encode the payload as UTF-8 bytes before hashing
- Use Python's `hmac` module with `hashlib.sha256`
- Return the digest as a 64-character hex string (lowercase)

**Test:** `test_the_signature_is_hmac_sha256_in_hex()` verifies the signature matches the expected HMAC-SHA256 output, that different payloads and keys produce different signatures, and that all characters are valid hex digits.

---

### FR2: Build signed tokens
**Function:** `make_token(claim_id: str, decision: str, expires_at: int, key: bytes) -> str`

The function builds a token in the format `claim_id.decision.expires_at.signature` where the signature is the HMAC-SHA256 of the first three parts joined by dots.

- Join claim_id, decision, and expires_at (as a string) with dots
- Call `sign()` on this payload with the key
- Return the payload with the signature appended after a fourth dot

**Test:** `test_a_good_link_works()` verifies the token has the correct format with exactly 3 dots and that `check_token()` accepts it.

---

### FR3: Validate tokens
**Function:** `check_token(token: str, key: bytes, now: int) -> tuple[str, str, str]`

The function validates a token and returns `(outcome, claim_id, decision)` where outcome is "ok", "invalid", or "expired".

**Validation steps (in order):**
1. **Form check:** Split the token by dots; must have exactly 4 parts
2. **Format check:** 
   - claim_id matches pattern `EXP-\d+` (EXP- followed by digits)
   - decision is exactly "approve" or "reject" (lowercase)
   - expires_at is 1-12 digits
   - signature is exactly 64 lowercase hexadecimal characters
3. **Signature check:** Compute HMAC-SHA256 of the first three parts and compare with `hmac.compare_digest()`
4. **Expiry check:** If `now >= expires_at`, the token is expired

**Return values:**
- Invalid form or bad signature: `("invalid", "", "")`
- Expired: `("expired", claim_id, decision)` - return the parsed values for logging
- Valid: `("ok", claim_id, decision)`

**Why this order:** Check form and signature before expiry. If a token is both malformed and expired, "invalid" wins because we validate structure first. This prevents processing of garbage data.

**Tests:**
- `test_a_changed_letter_is_refused()` verifies any character change invalidates the token
- `test_a_link_signed_with_another_key_is_refused()` verifies signature checking
- `test_a_badly_formed_token_is_refused()` verifies format validation
- `test_an_expired_link_is_refused()` verifies expiry at exactly the timestamp (now >= expires_at means expired)

---

### FR4: Record decisions with "first click wins"
**Function:** `record_decision(conn: sqlite3.Connection, claim_id: str, new_status: str) -> bool`

The function records the manager's decision only if the claim is still waiting, using one atomic UPDATE operation. Returns True if this was the first click, False if someone already decided.

**Implementation:**
- Execute one UPDATE: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`
- Check `cursor.rowcount`: 1 means this click was first, 0 means already decided
- Return True for first click, False otherwise
- Do not commit; `approvals.py` manages the transaction

**Why one UPDATE:** Two simultaneous clicks could both pass a separate read check, but only one UPDATE can match the WHERE clause because SQLite locks the row. The row count definitively tells us whether this click changed anything.

**Tests:**
- `test_the_first_click_records_the_decision()` verifies the first click sets status and decided_by
- `test_a_second_click_changes_nothing()` verifies the second click returns False and leaves the status unchanged
- `test_a_claim_that_is_not_waiting_is_never_changed()` verifies claims with other statuses are untouched

---

## Guardrails

### G1: Links cannot be forged or altered
**Threat:** An attacker tries to create their own approval link or modify an existing one (change claim ID, switch approve to reject, extend expiry).

**Mitigation:** Each token includes an HMAC-SHA256 signature computed with a secret key known only to the server. HMAC is a cryptographic hash that cannot be generated without the key. Changing any character in the token breaks the signature, causing `check_token()` to return "invalid".

**Code enforcement:** 
- `sign()` uses `hmac.new()` with the secret key
- `check_token()` recomputes the signature and compares with `hmac.compare_digest()`, which prevents timing attacks

**Verification:** `test_a_changed_letter_is_refused()` and `test_a_link_signed_with_another_key_is_refused()` confirm signature validation works.

---

### G2: Only the first decision counts
**Threat:** A manager clicks Approve, then Reject (or clicks twice), or two managers click different decisions at the same moment.

**Mitigation:** `record_decision()` uses one guarded UPDATE with `WHERE status = 'manager_review'`. After the first click changes the status to "approved" or "rejected", the WHERE clause no longer matches, so subsequent UPDATEs affect zero rows.

**Code enforcement:**
- One UPDATE statement: `UPDATE ... WHERE claim_id = ? AND status = 'manager_review'`
- Check `cursor.rowcount` to determine if the UPDATE changed a row
- No separate read-then-write, which could have a race condition

**Verification:** `test_a_second_click_changes_nothing()` confirms the second click returns False and leaves the first decision in place.

---

### G3: Timing attacks are prevented
**Threat:** An attacker with a forged token tries to guess the signature by measuring how long signature comparison takes. If the system uses `==`, it might stop comparing at the first wrong character, taking less time for signatures that start correctly.

**Mitigation:** Use `hmac.compare_digest()`, which compares every character in constant time regardless of where differences occur.

**Code enforcement:** The rules require "`hmac.compare_digest`, never `==`" for signature comparison in `check_token()`.

**Verification:** Code review in the checklist confirms `hmac.compare_digest()` is used.

---

### G4: The secret key never leaks
**Threat:** The secret key appears in logs, error messages, test output, or is committed to version control.

**Mitigation:** 
- `data/approval.key` is already in `.gitignore`
- The four functions accept `key` as a parameter but never print, log, or return it
- `approvals.py` manages the key and never exposes it

**Code enforcement:** 
- `links.py` has no print or logging statements
- The finish checklist includes a key check on staged files

**Verification:** `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` finds no keys in staged files, and `git check-ignore data/approval.key` confirms the key file is ignored.

---

### G5: Transactions are managed correctly
**Threat:** `record_decision()` commits its own transaction, interfering with `approvals.py`'s transaction management, or leaving the database in an inconsistent state if an error occurs.

**Mitigation:** `record_decision()` does not call `conn.commit()`. The caller (`approvals.decide()`) wraps it in a transaction and commits only if the decision was recorded.

**Code enforcement:** `record_decision()` contains no commit statement. The docstring says "Don't commit: approvals.py runs this inside its own transaction."

**Verification:** `approvals.py` calls `record_decision()` inside a `BEGIN IMMEDIATE` transaction and commits only after updating `approval_requests`. Code review confirms `record_decision()` has no commit.

---

## Summary
Four functions implement signed approval links with "first click wins" logic, enforcing that links cannot be forged and only the first decision is recorded. HMAC-SHA256 signatures prevent tampering, constant-time comparison prevents timing attacks, and a guarded UPDATE prevents race conditions.
