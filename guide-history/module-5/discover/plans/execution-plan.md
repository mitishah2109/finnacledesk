# Execution Plan: Module 5

## Files to change

**1. `links.py`**
- Fill in `sign()`: import `hmac` and `hashlib`, compute HMAC-SHA256, return as hex
- Fill in `make_token()`: join the three parts with dots, call `sign()`, append signature
- Fill in `check_token()`: parse the token, validate each part's form, check the signature with `hmac.compare_digest()`, check expiry, return the appropriate tuple
- Fill in `record_decision()`: execute one guarded UPDATE with WHERE clause checking `status = 'manager_review'`, return whether a row was changed

## Tests to run

1. **Module 5 tests:** `uv run pytest tests/test_module5.py` must pass all tests
2. **All tests:** `uv run pytest` must pass, ensuring earlier modules still work
3. **Approval list:** `uv run approvals.py list` must show at least one waiting claim with links
4. **Decision recording:** `uv run approvals.py decide "<approve link>"` must print "Decision recorded: approved", and running it again must print "Decision already recorded"
5. **Code quality:** `uv run check.py` must pass

## What I will not do

- I will not change `approvals.py`, `approval_pages.py`, or `tests/test_module5.py` (they are given)
- I will not add web routes or modify the FastAPI application
- I will not change how the secret key is stored or loaded
- I will not add logging or print statements to the functions
- I will not change the token format or add new validation beyond what the requirements specify
