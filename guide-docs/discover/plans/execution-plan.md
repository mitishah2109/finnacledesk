# Execution Plan: Module 3a

## Files to Change

### 1. `finnacle_mcp_server/server.py`
Add the `get_my_expense_claims` tool function after the existing `search_handbook` tool. This is the only file that changes.

**What I'll add:**
- An empty Pydantic model `GetMyExpenseClaimsInput` to enforce no input parameters
- The `@mcp.tool()` decorated function `get_my_expense_claims` with a Context parameter
- Logic to read `asker_id` from `ctx.request_context.meta` using `getattr()`
- Error handling when `asker_id` is `None`
- CSV reading from `data/expense_claims.csv` with existence check
- Filtering by `employee_id == asker_id`
- Sorting by `submitted_on` descending
- Logging to stderr at INFO level

## Tests to Run

### 1. `uv run pytest tests/test_module3a.py`
Runs all 7 tests:
- Tool exists in the MCP server's tool list
- E017 sees only EXP-0033
- E012 sees EXP-0031 and EXP-0027 in that order
- Each claim has the 8 expected fields with correct date format
- Tool's input schema has no properties
- Call with no asker raises an error mentioning "asker"
- Unknown employee E999 gets an empty list

### 2. `uv run tools_check.py --as E017`
Manual check that the tool returns only EXP-0033 for E017.

### 3. `uv run tools_check.py --as E012`
Manual check that the tool returns only EXP-0031 and EXP-0027 for E012.

### 4. `uv run check.py`
Runs the project's lint and format checks.

## What I Will Not Do

- Change `mcp_runtime.py` (it already passes `asker_id` in `_meta`)
- Change `tests/test_module3a.py` (it's locked)
- Change `data/expense_claims.csv` or `data/employees.csv` (they're given data)
- Add any other tools or features beyond `get_my_expense_claims`
- Join with `employees.csv` to include employee names in the result
- Filter claims by status (approved, pending) unless explicitly in the arguments
