# Requirements Verification Questions: Module 3a

Please answer each question by writing your choice (A, B, C, D, or Other) on the `[Answer]:` line.

---

## Question 1: How should the tool handle an employee with no claims?

A. Return an empty list `[]`  
B. Return an error saying "You have no claims"  
C. Return `null`  
D. Other (please describe)

**Recommended:** A

**Why:** An empty list is the simplest result for "no data". The model or the UI can decide how to explain it. The test `test_an_unknown_employee_gets_no_claims` expects this.

[Answer]:A

---

## Question 2: What should the tool return when there's no asker_id in _meta?

A. Return an empty list (treat as unknown employee)  
B. Raise an error that includes the word "asker"  
C. Return all claims in the system  
D. Other (please describe)

**Recommended:** B

**Why:** If the desk doesn't tell the tool who is asking, something in the system is broken. The test `test_a_call_with_no_asker_is_refused` expects an error with "asker" in the message.

[Answer]:B

---

## Question 3: Should the tool log who is asking and how many claims were returned?

A. Yes, log to stderr at INFO level, like `search_handbook` does  
B. Yes, log to stdout  
C. No logging needed  
D. Other (please describe)

**Recommended:** A

**Why:** Logging who called the tool helps when debugging, and stderr is safe (stdout breaks the MCP protocol). Following the existing pattern keeps the server consistent.

[Answer]:A

---

## Question 4: How should dates be formatted in the JSON result?

A. YYYY-MM-DD (for example "2026-12-07")  
B. DD/MM/YYYY (for example "07/12/2026")  
C. ISO 8601 with time (for example "2026-12-07T00:00:00Z")  
D. Other (please describe)

**Recommended:** A

**Why:** The test `test_each_claim_has_the_described_fields` expects `"2026-12-07"`. YYYY-MM-DD is simple, unambiguous, and sorts naturally.

[Answer]:A

---

## Question 5: Should the tool validate that the CSV file exists before reading it?

A. Yes, raise a clear error if the file is missing  
B. No, let the Python CSV reader raise its own error  
C. Return an empty list if the file is missing  
D. Other (please describe)

**Recommended:** A

**Why:** A missing data file is a system problem, not a "no results" case. A clear error helps whoever is running the desk fix the setup.

[Answer]:A

---

## Question 6: Should amounts include the currency symbol or just the number?

A. Just the number (for example `4200`)  
B. With rupee symbol (for example `₹4200`)  
C. As a string with symbol (for example `"₹4,200"`)  
D. Other (please describe)

**Recommended:** A

**Why:** The CSV has plain numbers, and the tool's description will say "amounts in rupees". Keeping them as numbers makes the AI model's work easier (it can compare or sum without parsing strings).

[Answer]:A

---

## Assumptions

1. **CSV structure matches the given files:** The tool will read `data/expense_claims.csv` and expect columns `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount`, `status`, `decided_by`, `submitted_on`. If a column is missing, the tool will fail.

2. **Sorting is by submitted_on descending:** "Newest first" means the most recently submitted claim comes first. The CSV has `submitted_on` for this.

3. **All fields in the CSV go into the result:** Each claim in the JSON includes every column from the CSV row, even if some (like `decided_by`) are empty strings for pending claims.

4. **The tool is stateless:** It reads the CSV fresh on every call. If the file changes (a new claim added), the next call sees the new data.

5. **Employee IDs are case-sensitive:** `E017` and `e017` are different. The CSV uses uppercase, so the comparison is exact.

