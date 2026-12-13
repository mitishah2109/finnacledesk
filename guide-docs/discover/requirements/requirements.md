# Module 4: Requirements

## Goal

Implement `decide_claim()` in `claim_rules.py` to decide whether a meal expense claim is approved, refused, or needs manager review, using three finance policy rules checked in pure Python code that cannot be manipulated by prompt injection.

## Functional Requirements

### FR1: Check meal limit by employee grade (FIN-001)
The claim amount must be at or under the meal limit for the employee's grade. Grades 1, 2, and 3 have limits of ₹1,500, ₹2,000, and ₹2,500. If the grade is empty or not in the rule card, send to manager review. A claim exactly at the limit passes; one rupee over goes to manager review.

**Test:** `test_exactly_at_the_meal_limit_passes()` with ₹2,500 for grade 3 passes; `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval()` with ₹2,501 goes to manager review. `test_no_known_limit_for_the_grade_goes_to_the_manager()` with an empty grade goes to manager review.

### FR2: Check 30-day deadline (FIN-003)
The expense date must be at most 30 days old. Calculate age as `(today - expense_date).days`. An expense exactly 30 days old passes; 31 days old is refused with decided_by "FIN-003".

**Test:** `test_thirty_days_old_passes()` with an expense from 30 days ago passes; `test_thirty_one_days_old_is_refused_by_fin_003()` with 31 days ago is refused.

### FR3: Check for duplicates (FIN-008)
Refuse if any earlier claim from this employee has the same vendor and expense date. Normalize vendors by converting to lowercase and reducing runs of whitespace to single spaces, so "CAFE AROMA" matches "Cafe  Aroma ". Build a set of (normalized_vendor, date) pairs once from earlier_claims for fast lookup. A duplicate is refused with decided_by "FIN-008".

**Test:** `test_a_duplicate_is_refused_by_fin_008()` refuses when earlier_claims contains the same vendor and date; `test_same_vendor_on_another_day_is_not_a_duplicate()` approves when only the vendor matches.

### FR4: Check all three rules and record all results
Check all three rules every time and record each check with rule_id, name, what was compared (checked), and whether it passed. Even if FIN-001 fails, still check FIN-003 and FIN-008 so the full picture is visible.

**Test:** `test_each_check_says_what_was_compared()` confirms each check has a non-empty "checked" field and a boolean "passed" field.

### FR5: Decide with correct precedence
If FIN-008 (duplicate) fails, refuse with decided_by "FIN-008". Else if FIN-003 (deadline) fails, refuse with decided_by "FIN-003". Else if FIN-001 fails (over limit or unknown grade), manager review with decided_by "". Else approved with decided_by "AUTO-001". Duplicates take precedence over deadline failures.

**Test:** `test_a_duplicate_wins_over_the_deadline()` with both FIN-008 and FIN-003 failing returns decided_by "FIN-008".

## Guardrails

**G1: Keep the function pure.** No AI call, no file read, no database query, no clock or environment access inside `decide_claim()`. Everything it needs arrives as arguments. This makes the decision deterministic and impossible to manipulate through prompt injection, and makes testing simple.

**How enforced:** The function signature takes all inputs as arguments (claim dict, rules dict, earlier_claims list, today as datetime.date). The tests run without any external dependencies.

**G2: Anything not clearly approved goes to manager review, never to automatic approval.** If we can't determine the right decision (unknown grade, missing data), a person reviews it. Only claims that definitively pass all three rules are approved automatically.

**How enforced:** The logic returns "manager_review" for any ambiguous case (grade not in meal_limit dict, or amount over the limit), and "approved" only when all three checks pass.

**G3: Dates are compared as date objects, not strings.** Comparing dates as strings ("2026-11-09" < "2026-12-09") happens to work for ISO format, but it's error-prone if the format changes. Date arithmetic (today - expense_date) requires date objects.

**How enforced:** Parse claim["expense_date"] to datetime.date using `datetime.date.fromisoformat()`, and compare dates using timedelta.days.

## Success Criteria

The module passes when:

1. `uv run pytest tests/test_module4.py` passes all 11 tests.
2. `uv run pytest` passes all tests including earlier modules.
3. Filing RC-14 as E012 with `uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012` returns "Approved automatically (AUTO-001)".
4. `uv run check.py` passes every line.
