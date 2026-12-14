# Requirements: Module 5

## Goal

Fill in four functions in `links.py` so the manager can approve or reject claims through signed links that cannot be forged, and where only the first click is recorded even if two arrive at the same moment.

## Functional Requirements

**FR1: Sign a payload with HMAC-SHA256**  
`sign(payload, key)` returns the HMAC-SHA256 signature of the payload (UTF-8 encoded) using the secret key, as 64 lowercase hexadecimal characters.

**FR2: Make a signed token**  
`make_token(claim_id, decision, expires_at, key)` returns a token in the form `claim_id.decision.expires_at.signature`, where the signature is the result of `sign()` over the first three parts joined with dots.

**FR3: Validate a token's form and signature**  
`check_token(token, key, now)` validates that:
- The token has exactly four dot-separated parts
- The claim ID matches the pattern `EXP-\d+` (e.g., EXP-0035)
- The decision is either "approve" or "reject"
- The expiry is 1 to 12 digits
- The signature is exactly 64 hexadecimal characters
- The signature matches what `sign()` produces for the first three parts

**FR4: Check token expiry**  
`check_token()` returns "expired" (not "ok") when the current time `now` is at or after the token's `expires_at` timestamp. Otherwise, if the form and signature are valid, it returns "ok".

**FR5: Return appropriate outcomes**  
`check_token()` returns a tuple `(outcome, claim_id, decision)` where:
- `outcome` is "ok" if the token is valid and not expired
- `outcome` is "expired" if the token is valid but `now >= expires_at`
- `outcome` is "invalid" if the form is wrong or the signature doesn't match
- For "invalid", `claim_id` and `decision` are empty strings

**FR6: Record the manager's decision once**  
`record_decision(conn, claim_id, new_status)` updates the claim's status to `new_status` and sets `decided_by` to `'manager'`, but only if the claim's current status is `'manager_review'`. It returns `True` if the update changed a row (this click was first), or `False` if no row was changed (someone already decided).

## Guardrails

**G1: Timing-attack resistance**  
Signatures must be compared using `hmac.compare_digest()`, never with `==`. This ensures the comparison takes constant time, so an attacker cannot learn anything about the correct signature by measuring how long the comparison takes.

*How enforced:* The code will use `hmac.compare_digest()` for all signature comparisons in `check_token()`.

**G2: Race condition safety (first click wins)**  
When two approve/reject clicks arrive at the same moment, only the first must be recorded. Reading the status and then writing in separate steps would allow both to pass the check.

*How enforced:* `record_decision()` uses one guarded UPDATE statement: `UPDATE claims SET status = ?, decided_by = ? WHERE claim_id = ? AND status = 'manager_review'`. The `WHERE` clause ensures the update only succeeds if the claim is still waiting. The row count (0 or 1) tells whether this click was first.

**G3: Transaction ownership**  
`record_decision()` must not commit, because `approvals.py` wraps it in its own transaction and may need to roll back.

*How enforced:* `record_decision()` calls `conn.execute()` but never calls `conn.commit()` or `conn.rollback()`.

**G4: Secret key confidentiality**  
The secret key must never be printed, logged, or committed to version control.

*How enforced:* None of the four functions print or log anything. The key lives in `data/approval.key`, which is already in `.gitignore`.

## Tests

**Test for FR1:** `test_the_signature_is_hmac_sha256_in_hex()` checks that `sign()` produces the expected HMAC-SHA256 hex string, that different payloads and keys give different signatures, and that every character is a hex digit.

**Test for FR2:** `test_a_good_link_works()` checks that `make_token()` produces a token starting with the claim ID and decision, with exactly three dots, and that `check_token()` returns `("ok", claim_id, decision)` for it.

**Test for FR3:** `test_a_changed_letter_is_refused()` checks that changing any part of the token (signature, decision, claim ID, or expiry) makes `check_token()` return `("invalid", "", "")`. `test_a_link_signed_with_another_key_is_refused()` checks that a token signed with a different key is invalid. `test_a_badly_formed_token_is_refused()` checks that tokens with the wrong number of parts or nonsense are invalid.

**Test for FR4:** `test_an_expired_link_is_refused()` checks that a token with `expires_at = now - 1` or `expires_at = now` returns `("expired", claim_id, decision)`.

**Test for FR5:** All the above tests confirm the tuple structure.

**Test for FR6:** `test_the_first_click_records_the_decision()` checks that the first call to `record_decision()` returns `True` and updates the database. `test_a_second_click_changes_nothing()` checks that a second call returns `False` and leaves the status unchanged. `test_a_claim_that_is_not_waiting_is_never_changed()` checks that if the status is not `'manager_review'`, the function returns `False` and changes nothing.

**Integration tests (success criteria):** After the code is written, the full test suite passes (`uv run pytest`), the approval command-line tool works (`uv run approvals.py list` and `decide`), and `uv run check.py` passes.
