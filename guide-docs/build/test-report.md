# Test Report: Module 3a

All tests passed. The `get_my_expense_claims` tool is working correctly.

## Test Results

### 1. Unit tests: `uv run pytest tests/test_module3a.py`

```
.......                                                                  [100%]
7 passed in 9.69s
```

All 7 tests passed:
- `test_the_tool_exists`: The MCP server lists the tool
- `test_an_employee_sees_only_their_own_claims`: E017 sees only EXP-0033
- `test_claims_come_newest_first`: E012's claims are sorted correctly (EXP-0031, then EXP-0027)
- `test_each_claim_has_the_described_fields`: Claims have all 8 fields with correct date format
- `test_the_tool_takes_no_inputs`: The tool's input schema has no properties
- `test_a_call_with_no_asker_is_refused`: Calling without asker_id raises an error mentioning "asker"
- `test_an_unknown_employee_gets_no_claims`: E999 gets an empty list

### 2. Manual check for E017: `uv run tools_check.py --as E017`

```
Claims for E017: 1
[
  {
    "claim_id": "EXP-0033",
    "employee_id": "E017",
    "expense_date": "2026-12-07",
    "vendor": "The Bay Leaf",
    "category": "client_entertainment",
    "amount": 4200,
    "status": "pending",
    "decided_by": "",
    "submitted_on": "2026-12-08"
  }
]
```

E017 sees only their own claim (EXP-0033). No other employee's claims are visible.

### 3. Manual check for E012: `uv run tools_check.py --as E012`

```
Claims for E012: 2
[
  {
    "claim_id": "EXP-0031",
    "employee_id": "E012",
    "expense_date": "2026-12-02",
    "vendor": "Cafe Aroma",
    "category": "meal",
    "amount": 1840,
    "status": "approved",
    "decided_by": "AUTO-001",
    "submitted_on": "2026-12-02"
  },
  {
    "claim_id": "EXP-0027",
    "employee_id": "E012",
    "expense_date": "2026-11-20",
    "vendor": "Chai Point",
    "category": "meal",
    "amount": 420,
    "status": "approved",
    "decided_by": "AUTO-001",
    "submitted_on": "2026-11-21"
  }
]
```

E012 sees only their two claims (EXP-0031 and EXP-0027), newest first (by submitted_on).

### 4. Project checks: `uv run check.py`

```
Results: 8/8 checks passed
✓ All checks passed! FinnacleDesk is ready to use.
```

All environment checks, API endpoints, and the handbook search are working correctly.

## Summary

The tool is secure and functional:
- Employees see only their own claims
- Claims are sorted newest first
- The tool has no input parameters, so the AI model cannot request another employee's data
- The asker_id comes from the system (_meta), not from the model
- All fields have the correct format (dates as YYYY-MM-DD, amounts as numbers in rupees)
