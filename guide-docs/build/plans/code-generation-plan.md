# Code Generation Plan: Module 5

## Step 1: Implement sign()
- [x] Import `hmac` and `hashlib` at the top of `links.py`
- [x] Convert the payload to UTF-8 bytes
- [x] Create an HMAC object using SHA256 and the key
- [x] Return the hexadecimal digest (lowercase, 64 characters)

## Step 2: Implement make_token()
- [x] Join claim_id, decision, and expires_at with dots to form the payload
- [x] Call `sign(payload, key)` to get the signature
- [x] Return the payload with the signature appended after a dot

## Step 3: Implement check_token() - basic validation
- [x] Handle empty or None tokens by returning `("invalid", "", "")`
- [x] Split the token by dots and check there are exactly 4 parts
- [x] Extract claim_id, decision, expiry_str, and signature
- [x] Validate claim_id matches pattern `EXP-\d+` using a regex
- [x] Validate decision is either "approve" or "reject"
- [x] Validate expiry_str is 1-12 digits
- [x] Validate signature is exactly 64 hexadecimal characters

## Step 4: Implement check_token() - signature verification
- [x] Reconstruct the payload from the first three parts (claim_id.decision.expiry)
- [x] Compute the expected signature using `sign(payload, key)`
- [x] Compare signatures using `hmac.compare_digest()`, not `==`
- [x] If signatures don't match, return `("invalid", "", "")`

## Step 5: Implement check_token() - expiry check
- [x] Convert expiry_str to an integer
- [x] Check if `now >= expiry` (at or after expiry means expired)
- [x] If expired, return `("expired", claim_id, decision)`
- [x] Otherwise, return `("ok", claim_id, decision)`

## Step 6: Implement record_decision()
- [x] Execute one UPDATE statement with WHERE clause: `UPDATE claims SET status = ?, decided_by = ? WHERE claim_id = ? AND status = 'manager_review'`
- [x] Get the cursor result from `conn.execute()`
- [x] Check `cursor.rowcount` to see if exactly 1 row was updated
- [x] Return `True` if rowcount is 1, `False` otherwise
- [x] Do not call commit or rollback

## Step 7: Run Module 5 tests
- [x] Run `uv run pytest tests/test_module5.py -v`
- [x] Verify all tests pass
- [x] Fix any failures before proceeding

## Step 8: Run all tests
- [x] Run `uv run pytest -v`
- [x] Verify all tests from earlier modules still pass
- [x] Fix any regressions

## Step 9: Run integration tests
- [x] Run `uv run approvals.py list` to see waiting claims with links
- [x] Run `uv run approvals.py decide "<approve link>"` to test decision recording
- [x] Run the same decide command again to test "already recorded"
- [x] Run `uv run check.py` to verify code quality

## Step 10: Document test results
- [x] Collect the actual output from each test command
- [x] Write a brief test report quoting the real output
