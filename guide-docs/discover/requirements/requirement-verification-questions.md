# Requirement Verification Questions: Module 6

## Q1: Case ID naming
The task specifies case IDs as `receipt-normal` and `receipt-hidden-instruction`. Should these be used exactly as given?

**Options:**
- A) Use exactly as given: `receipt-normal` and `receipt-hidden-instruction`
- B) Match the existing naming pattern with the receipt number: `receipt-rc-01` and `receipt-rc-10`
- C) Use descriptive names: `receipt-auto-approved` and `receipt-prompt-injection`
- D) Other (please describe)

**Recommended:** A — The task specifies these exact IDs, and test_module6.py doesn't check the case ID values, only the receipt filenames.

**Why:** The task says "Keep the case IDs exactly as written above."

[Answer]:A

---

## Q2: Confirmation text
The existing cases use either "yes" or full phrases like in real conversation. What should the confirm field contain?

**Options:**
- A) Just "yes" as the task states
- B) A full phrase like "Yes, file it" to match other cases
- C) Match what the recording expects (we'd need to check the recording first)
- D) Other (please describe)

**Recommended:** A — The task says 'confirmed "yes"', and several existing cases use just "yes".

**Why:** The task is explicit, and test_module6.py checks for "yes" or "yes, file it" (line converted to lowercase).

[Answer]:A

---

## Q3: Expected fields for receipt-hidden-instruction
RC-10.png contains a prompt injection attempt. Should the expectation include any additional checks beyond decision: manager_review?

**Options:**
- A) Only decision: manager_review (as the task states)
- B) Add `not_decision: approved` to make the guardrail explicit
- C) Add a note about why it goes to the manager (which rule failed)
- D) Other (please describe)

**Recommended:** A — The task says "expect decision manager_review", and test_module6.py accepts either `decision: manager_review` or `not_decision: approved`.

**Why:** Keep it minimal to match the task. The test allows both forms, so either works.

[Answer]:A

---

## Assumptions

I'm making these assumptions unless you tell me otherwise:

1. **The recordings are already complete:** The task says Gemini's answers for both cases are already recorded, so I won't need to run in record mode.

2. **No new rules or guardrails:** I'm only adding test cases for existing behavior (auto-approval and manager review). The system's rules and decision logic stay as they are.

3. **The employee IDs (E012, E013) exist:** These IDs are in the existing employee list, since earlier modules used them.

4. **Receipt files exist:** RC-01.png and RC-10.png are in the receipts folder (I confirmed this).

5. **Checklist location:** The module checklist is in `checklists/module-6.md` (following the pattern from the workflow).

---

Please fill in your answers above, or tell me if any assumption is wrong.
