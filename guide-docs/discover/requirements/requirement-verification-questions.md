# Requirements Verification Questions: Module 5

## Q1: Token expiry boundary condition
When checking if a token is expired, should a token be considered expired **at** its expiry timestamp, or only **after** it?

**Options:**
- A. Expired at the expiry timestamp (now >= expires_at) ✓ **Recommended**
- B. Expired only after the expiry timestamp (now > expires_at)
- C. Other (please describe)

**Why recommended:** The docstring says "now is at or after the expiry", and the test `test_an_expired_link_is_refused()` checks that a token with `expires_at = NOW` is expired when checked at time `NOW`.

[Answer]:A

---

## Q2: Claim ID validation pattern
The docstring says "claim IDs look like EXP-0035". Should `check_token()` validate that the claim ID starts with a known prefix and has digits after the hyphen?

**Options:**
- A. Yes, validate the form EXP-\d+ ✓ **Recommended**
- B. No, accept any claim_id as long as the token's other parts are valid
- C. Other (please describe)

**Why recommended:** The docstring explicitly says "wrong form: claim IDs look like EXP-0035", and the token pattern in `approvals.py` is `r"(EXP-\d+)\.(approve|reject)\.(\d{1,12})\.([0-9a-f]{64})"`, showing the expected form.

[Answer]:A

---

## Q3: Signature comparison timing safety
When comparing signatures with `hmac.compare_digest()`, should we also validate the signature's format (64 hex characters) before comparing?

**Options:**
- A. Yes, check length and characters first, then use compare_digest ✓ **Recommended**
- B. No, compare_digest can handle any input safely
- C. Other (please describe)

**Why recommended:** Validating format first catches malformed tokens early and cleanly, while still using `compare_digest()` for the actual signature comparison to prevent timing attacks.

[Answer]:A

---

## Q4: Empty or whitespace tokens
How should `check_token()` handle empty strings, whitespace-only strings, or None?

**Options:**
- A. Return ("invalid", "", "") immediately ✓ **Recommended**
- B. Let the parsing fail naturally and catch the exception
- C. Other (please describe)

**Why recommended:** Explicit early checks make the code clearer and avoid unnecessary parsing attempts. The test `test_a_badly_formed_token_is_refused()` checks the empty string.

[Answer]:A

---

## Q5: Expiry timestamp format
The token format shows expiry as "seconds since 1970, UTC". Should we validate that the expiry is a reasonable number (e.g., positive, not absurdly large)?

**Options:**
- A. Yes, validate that expiry is 1 to 12 digits ✓ **Recommended**
- B. No, any integer that parses is acceptable
- C. Other (please describe)

**Why recommended:** The token pattern in `approvals.py` explicitly limits expiry to `\d{1,12}`, which prevents overflow issues and matches realistic timestamps.

[Answer]:A

---

## Q6: Database transaction handling in record_decision()
The function must not commit, as `approvals.py` manages the transaction. Should `record_decision()` create a cursor or use the connection directly?

**Options:**
- A. Use the connection directly with conn.execute() ✓ **Recommended**
- B. Create a cursor with conn.cursor()
- C. Other (please describe)

**Why recommended:** Using `conn.execute()` is simpler and matches the pattern in the existing code and tests. The row count is available via `cursor.rowcount` from the returned cursor object.

[Answer]:A

---

## Assumptions

Based on the given files and the module prompt, I am making these assumptions:

1. **HMAC-SHA256 output format:** The signature is the hex digest (lowercase), which is exactly 64 characters.

2. **Token parts separator:** The token parts are joined with a single dot character (`.`), no spaces.

3. **Decision values:** Only "approve" and "reject" are valid decision values in a token.

4. **Database columns:** The claims table has `status` and `decided_by` columns. When the manager decides, `decided_by` is set to the string `'manager'`.

5. **Row count semantics:** An UPDATE statement that changes zero rows (because the WHERE clause matched nothing) has `rowcount = 0`; changing one row has `rowcount = 1`.

6. **Function independence:** Each of the four functions can be tested and work independently. `sign()` doesn't call the others; `make_token()` calls `sign()`; `check_token()` calls `sign()` to verify; `record_decision()` is independent.
