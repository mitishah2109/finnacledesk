# Module 4: Requirements Verification Questions

Please fill in your answer on the `[Answer]:` line under each question.

---

## Question 1: Order of rule checking

The three rules are FIN-001 (meal limit), FIN-003 (deadline), and FIN-008 (duplicates). The docstring says "in this order," but we need to decide: should we check all three rules even if the first one fails, or stop at the first failure?

**Options:**
- **A. Check all three rules every time** (my recommendation)
- B. Stop checking after the first failure
- C. Check only the refusal rules (FIN-003 and FIN-008) if FIN-001 fails
- D. Other (please describe)

**Why I recommend A:** The test `test_a_duplicate_wins_over_the_deadline()` expects FIN-008 as the decided_by even though FIN-003 also fails. This means we must check all rules and pick the highest-priority refusal. Also, showing all checks helps the employee and manager understand what went wrong.

[Answer]:A

---

## Question 2: Exact day boundary for the 30-day deadline

Today is 2026-12-09 in the tests. An expense from 2026-11-09 (exactly 30 days ago) passes, and 2026-11-08 (31 days ago) is refused.

Should the check be:
- **A. (today - expense_date).days <= 30** (my recommendation)
- B. (today - expense_date).days < 31
- C. Other calculation (please describe)
- D. These are equivalent; use whichever is clearer

**Why I recommend A:** It directly expresses "at most 30 days old" as the docstring says. Both A and B give the same result, but A matches the business language.

[Answer]:A

---

## Question 3: Vendor normalization for duplicate detection

The test shows "CAFE AROMA" matching "Cafe  Aroma " (with extra spaces). Should normalization:
- **A. Convert to lowercase and reduce all runs of whitespace to single spaces** (my recommendation)
- B. Convert to lowercase and remove all spaces entirely
- C. Only trim leading/trailing spaces but keep case
- D. Other (please describe)

**Why I recommend A:** This catches typos and formatting differences (someone typing two spaces, or inconsistent capitalization) while still keeping "Cafe Aroma" distinct from "CafeAroma" (which might be a different vendor). It matches what the test expects.

[Answer]:A

---

## Question 4: When a claim has multiple failures

If a claim fails both FIN-001 (over limit) and FIN-003 (too old), which should be the decision?
- **A. First refusal rule that fails: FIN-003 beats FIN-008** (my recommendation based on test)
- B. Manager review for FIN-001 failures, even if other rules would refuse
- C. The most severe failure
- D. Other (please describe)

**Why I recommend A:** The test `test_a_duplicate_wins_over_the_deadline()` shows FIN-008 wins over FIN-003. The natural precedence is: duplicates (FIN-008) refuse immediately because they're definite fraud risk, then deadline (FIN-003) for policy compliance, then meal limit (FIN-001) goes to manager review if no refusal applies.

[Answer]:A

---

## Question 5: Empty or missing grade

If an employee has no grade ("" or not in the meal_limit dict), should we:
- **A. Send to manager_review with decided_by ""** (my recommendation)
- B. Refuse the claim with a specific rule
- C. Treat as grade "1" (most restrictive)
- D. Other (please describe)

**Why I recommend A:** The docstring says "anything not clearly fine goes to manager_review" and the test `test_no_known_limit_for_the_grade_goes_to_the_manager()` confirms this. An unknown grade means we can't automatically decide, so a person must review.

[Answer]:A

---

## Question 6: Format of the "checked" field in each check

Each check needs a "checked" field that says what was compared. For example:
- FIN-001: "₹2,600 against the grade 3 limit of ₹2,500"
- FIN-003: "2026-11-08 is 31 days old (limit: 30 days)"
- FIN-008: "Cafe Aroma on 2026-12-07: found in earlier claims"

Should the format be:
- **A. Human-readable with specific values, as shown above** (my recommendation)
- B. Shorter: just the values compared, like "2600 vs 2500"
- C. Technical: include the actual comparison like "amount=2600, limit=2500, passed=False"
- D. Other (please describe)

**Why I recommend A:** The test `test_each_check_says_what_was_compared()` requires that `check["checked"]` exists and is truthy (not empty). Clear, specific wording helps the employee understand why their claim was decided this way, and helps auditors review the decision later.

[Answer]:A

---

## Assumptions

Based on the code and tests, I'm assuming:

1. **Dates arrive as strings** in YYYY-MM-DD format in the claim dict, and I'll parse them to datetime.date objects for comparison.

2. **Amounts are already numbers** (float or int) in the claim dict, not strings.

3. **The earlier_claims list** contains dicts with at least "vendor" and "expense_date" keys; I won't assume other fields are present.

4. **Grade can be missing or empty**, and I'll handle both "" and grades not in the meal_limit dict the same way (manager review).

5. **The decision precedence** is: refuse by FIN-008 if duplicate, else refuse by FIN-003 if too old, else manager_review if over limit or no limit known, else approved with decided_by "AUTO-001".

6. **All three checks are always recorded** in the checks list, even if one fails, so the full picture is visible.

Please confirm these assumptions or correct any that are wrong.
