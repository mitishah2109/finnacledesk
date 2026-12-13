# Code Generation Plan: Module 3a

This is the step-by-step plan for adding the `get_my_expense_claims` tool to `finnacle_mcp_server/server.py`.

## Steps

- [x] **Step 1:** Add the empty Pydantic model `GetMyExpenseClaimsInput` after the existing `SearchHandbookInput` model. This model has no fields, ensuring the tool accepts no parameters.

- [x] **Step 2:** Add the `get_my_expense_claims` function with the `@mcp.tool()` decorator. The function signature has only the `ctx: Context` parameter (no other inputs).

- [x] **Step 3:** Write the tool's docstring for the AI model. Describe what it returns (a JSON list of expense claims), that it takes no input, and the format of each field (claim_id, employee_id, expense_date as YYYY-MM-DD, vendor, category, amount in rupees as a number, status, decided_by, submitted_on as YYYY-MM-DD).

- [x] **Step 4:** Inside the function, read the asker with `asker_id = getattr(ctx.request_context.meta, "asker_id", None)`. If `asker_id` is `None`, raise a `ValueError` with a message that includes the word "asker".

- [x] **Step 5:** Log the call at INFO level to stderr: `logger.info("get_my_expense_claims called by %s", asker_id)`.

- [x] **Step 6:** Check if `data/expense_claims.csv` exists using `Path("data/expense_claims.csv").exists()`. If not, raise a `FileNotFoundError` with a clear message.

- [x] **Step 7:** Read the CSV file using Python's `csv.DictReader`. Filter rows where `row["employee_id"] == asker_id`. Collect matching rows into a list.

- [x] **Step 8:** Convert the `amount` field from string to int for each claim. Keep all other fields as strings.

- [x] **Step 9:** Sort the list by `submitted_on` descending (newest first) using `sorted(claims, key=lambda c: c["submitted_on"], reverse=True)`.

- [x] **Step 10:** Return the sorted list as JSON using `json.dumps(claims, ensure_ascii=False)`.

- [x] **Step 11:** Add `import csv` and `from pathlib import Path` at the top of the file if they're not already there.

- [x] **Step 12:** Run `uv run pytest tests/test_module3a.py` and verify all tests pass.

- [x] **Step 13:** Run `uv run tools_check.py --as E017` and verify it lists only EXP-0033.

- [x] **Step 14:** Run `uv run tools_check.py --as E012` and verify it lists only EXP-0031 and EXP-0027.

- [x] **Step 15:** Run `uv run check.py` and verify every line passes.
