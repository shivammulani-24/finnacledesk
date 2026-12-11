# Module 5: Requirement Verification Questions

## Question 1: Signature encoding
When generating the HMAC-SHA256 signature in `sign()`, the payload string needs to be converted to bytes before hashing. Should I:

A. Use UTF-8 encoding (payload.encode('utf-8')) ✓ **Recommended**
B. Use ASCII encoding (payload.encode('ascii'))
C. Use the default encoding (payload.encode())
D. Other (please describe)

**Why UTF-8:** The docstring specifies "payload (as UTF-8)", and UTF-8 is the standard for Python 3 string encoding. It handles all characters that might appear in claim IDs.

[Answer]: A

---

## Question 2: Token validation - claim ID format
When checking a token in `check_token()`, the docstring says claim IDs "look like EXP-0035". Should I validate that the claim_id part:

A. Matches the exact pattern `EXP-` followed by digits (using regex) ✓ **Recommended**
B. Just check it's not empty
C. Check it starts with "EXP-" but allow any characters after
D. Other (please describe)

**Why exact pattern:** The docstring specifically mentions "wrong form" as invalid, and shows "EXP-0035" as the format. This prevents malformed tokens from being processed.

[Answer]: A

---

## Question 3: Token validation - expiry timestamp format
The expiry in a token is "seconds since 1970, UTC". Should I validate that the expiry part:

A. Contains only digits, no sign, allowing up to 12 digits ✓ **Recommended**
B. Contains only digits with any length
C. Is a valid integer that can be parsed
D. Other (please describe)

**Why 12 digits max:** The docstring says "the expiry is digits" for valid form. 12 digits covers timestamps through year 5138, which is reasonable. The TOKEN_PATTERN in approvals.py uses `\d{1,12}`.

[Answer]: A

---

## Question 4: Token validation - decision values
The decision part of a token must be either "approve" or "reject". Should I:

A. Accept only lowercase "approve" or "reject" exactly ✓ **Recommended**
B. Accept case-insensitive versions (Approve, APPROVE, etc.)
C. Accept abbreviated forms (app, rej)
D. Other (please describe)

**Why exact lowercase:** The docstring specifies "the decision is approve or reject", and the DECISIONS dict in approvals.py uses lowercase keys. The token examples in tests use lowercase.

[Answer]: B

---

## Question 5: Expired token return values
When a token is expired (now >= expiry), `check_token()` should return ("expired", claim_id, decision). Should I:

A. Return the claim_id and decision from the token even though it's expired ✓ **Recommended**
B. Return empty strings for claim_id and decision like for invalid tokens
C. Return the claim_id but empty decision
D. Other (please describe)

**Why return the values:** The test `test_an_expired_link_is_refused()` expects `check_token(token, KEY, NOW) == ("expired", "EXP-0035", "reject")`, not empty strings. This lets the system log which claim had an expired link attempt.

[Answer]: A

---

## Question 6: SQL UPDATE row count interpretation
In `record_decision()`, after executing the guarded UPDATE, should I:

A. Use `cursor.rowcount` to check if exactly 1 row changed, return True if so, False otherwise ✓ **Recommended**
B. Use `fetchone()` to check the result
C. Query the status afterwards to verify
D. Other (please describe)

**Why rowcount:** The docstring says "The row count says whether it changed a row: 1 means this click was first; 0 means someone already decided". SQLite's `cursor.rowcount` returns the number of rows modified by UPDATE.

[Answer]: A

---

## 7. Is a link valid at the exact moment it expires? 
Suggested answer: "No: at or after the expiry it is expired."

## 8. If a token is both badly formed and expired, which wins? 
Suggested answer: "Invalid wins: check the form and the signature before the expiry. Sign the first three parts joined by dots, and compare signatures with hmac.compare_digest, never ==."

## 9.  What happens to the transaction when the claim isn't waiting? 
Suggested answer: "record_decision() is one UPDATE with WHERE claim_id = ? AND status = 'manager_review', and the row count says whether it changed a row. No separate read first. approvals.py commits; record_decision() doesn't."

## 10. Should we add our own extra tests? 
Suggested answer: "No, the locked tests are enough. The secret key stays in data/approval.key; it is never printed, logged or committed."


## Assumptions

1. **Import statements:** I'll add `import hmac`, `import hashlib`, and `import re` at the top of `links.py` since they're needed for the implementation.

2. **Error handling:** I won't add try-except blocks around the cryptographic operations in `sign()` and `make_token()` since the given code in `approvals.py` doesn't show error handling for these functions, suggesting they should raise exceptions if something goes wrong.

3. **Token parsing:** I'll use `str.split('.')` to parse the token parts, checking that there are exactly 4 parts, since the token format is defined as "claim_id.decision.expiry.signature" with exactly three dots.

4. **Database cursor:** In `record_decision()`, I'll execute the UPDATE using `conn.execute()` which returns a cursor, and check its `rowcount` property immediately after execution.

5. **Status values:** The new_status parameter in `record_decision()` will be "approved" or "rejected" (past tense) as shown in the DECISIONS dict in approvals.py, while the WHERE clause checks for "manager_review" (the current status of waiting claims).

6. **Signature comparison timing:** Using `hmac.compare_digest()` instead of `==` prevents timing attacks where an attacker could measure how long the comparison takes to figure out which characters are correct.
