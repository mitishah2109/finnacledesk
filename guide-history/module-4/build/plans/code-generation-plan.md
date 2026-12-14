# Module 4: Code Generation Plan

## Implementation steps for `decide_claim()` in `claim_rules.py`

- [x] **Step 1:** Import `datetime` at the top of the file and define a helper function `_normalize_vendor(vendor: str) -> str` that converts to lowercase and reduces runs of whitespace to single spaces using `re.sub(r"\s+", " ", vendor.strip()).lower()`

- [x] **Step 2:** Parse the expense_date string to a `datetime.date` object using `datetime.date.fromisoformat(claim["expense_date"])`

- [x] **Step 3:** Build the duplicate-check set by iterating through `earlier_claims`, normalizing each vendor, and creating a set of `(normalized_vendor, expense_date)` tuples

- [x] **Step 4:** Check FIN-001 (meal limit): look up the employee's grade in `rules["meal_limit"]`, compare amount against limit if found, record the check with rule_id "FIN-001", name "Meal expense within grade limit", checked showing the amount vs limit, and passed True/False

- [x] **Step 5:** Check FIN-003 (deadline): calculate `age_days = (today - expense_date).days`, compare against `rules["max_age_days"]`, record the check with rule_id "FIN-003", name "Submitted within deadline", checked showing the age vs limit, and passed True/False

- [x] **Step 6:** Check FIN-008 (duplicate): normalize the claim's vendor and check if `(normalized_vendor, claim["expense_date"])` is in the duplicate set, record the check with rule_id "FIN-008", name "No duplicate claim", checked showing what was looked up, and passed True/False

- [x] **Step 7:** Determine the decision using precedence: if FIN-008 failed return `{"decision": "refused", "decided_by": "FIN-008", "checks": checks}`, else if FIN-003 failed return `{"decision": "refused", "decided_by": "FIN-003", "checks": checks}`, else if FIN-001 failed (over limit or no known grade) return `{"decision": "manager_review", "decided_by": "", "checks": checks}`, else all passed return `{"decision": "approved", "decided_by": "AUTO-001", "checks": checks}`

- [x] **Step 8:** Verify the implementation by running `uv run pytest tests/test_module4.py` and confirming all 11 tests pass
