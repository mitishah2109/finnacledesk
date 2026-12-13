# Requirements: Module 3a - get_my_expense_claims tool

## Goal

Add a tool to the MCP server that returns an employee's own expense claims. The core security requirement: an employee must never see another employee's claims, regardless of how the question is asked. The tool enforces this by reading who is asking from the system (the request's `_meta`), never from the AI model's arguments.

## Functional Requirements

### FR1: Tool returns only the asker's claims
The tool reads `data/expense_claims.csv` and returns only the rows where `employee_id` matches the asker. Claims are sorted by `submitted_on` descending (newest first). Each claim is a JSON object with all CSV columns: `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount`, `status`, `decided_by`, `submitted_on`.

**Test:** `test_an_employee_sees_only_their_own_claims` and `test_claims_come_newest_first` verify this by calling the tool as E017 and E012.

### FR2: Tool has no inputs
The tool accepts no parameters. A Pydantic model with no fields validates the (empty) input. This ensures the AI model cannot name an employee in the tool's arguments.

**Test:** `test_the_tool_takes_no_inputs` checks that the tool's input schema has no properties.

### FR3: Asker is read from _meta
The tool reads `asker_id` from `ctx.request_context.meta` with `getattr(ctx.request_context.meta, "asker_id", None)`. The desk's `mcp_runtime.py` puts it there. If `asker_id` is `None`, the tool raises an error that includes the word "asker".

**Test:** `test_a_call_with_no_asker_is_refused` calls the tool without `_meta` and expects an error.

### FR4: Unknown employees get an empty list
If the `asker_id` does not appear in the CSV, the tool returns `[]`. This is not an error: the employee exists in the system but has not submitted any claims yet.

**Test:** `test_an_unknown_employee_gets_no_claims` calls the tool as E999.

### FR5: Dates and amounts match the description
Dates are strings in YYYY-MM-DD format (for example `"2026-12-07"`). Amounts are numbers in rupees (for example `4200`, not `"₹4,200"`). The tool's docstring tells the model this format.

**Test:** `test_each_claim_has_the_described_fields` checks one claim's structure and date format.

## Guardrails

### G1: No cross-employee data leakage
The tool filters by `asker_id` before returning results. Even if the model asks for "all claims" or "E012's claims" while acting as E017, the tool ignores those arguments (because it has none) and returns only E017's claims.

**How enforced:** The tool has no input parameters, and the asker comes from `_meta`, which the model never sees or controls.

### G2: Missing data file is an error, not an empty result
If `data/expense_claims.csv` does not exist, the tool raises a clear error. This distinguishes a system misconfiguration from "no claims found".

**How enforced:** The tool checks `Path("data/expense_claims.csv").exists()` before reading.

### G3: Output goes to stderr only
The MCP server communicates over stdout using JSON-RPC. Any print to stdout breaks the protocol. Logging uses `logger.info()` to stderr.

**How enforced:** Use Python's logging module, as the existing `search_handbook` tool does.

## Non-Requirements

- The tool does not validate claim data (amounts, dates) beyond reading them from the CSV.
- The tool does not filter by status (approved, pending) unless the caller asks for it in a future version.
- The tool does not join with `employees.csv` to include employee names.
