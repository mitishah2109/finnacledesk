# Module 4: Execution Plan

## Goal
Implement `decide_claim()` in `claim_rules.py` to decide meal expense claims using three rules in pure Python.

## Files to change

### 1. `claim_rules.py`
Replace the `raise NotImplementedError` with the full implementation of `decide_claim()`.

**What it will do:**
- Parse the expense_date string to a datetime.date object
- Check FIN-001: compare claim amount against the meal limit for the employee's grade
- Check FIN-003: calculate claim age in days and compare against 30-day limit
- Check FIN-008: build a set of (normalized_vendor, date) pairs from earlier_claims and check if this claim is a duplicate
- Record all three checks with rule_id, name, what was compared, and pass/fail
- Return the decision based on precedence: refuse if duplicate (FIN-008), else refuse if too old (FIN-003), else manager review if over limit or unknown grade, else approved (AUTO-001)

## Tests to run

### 1. `uv run pytest tests/test_module4.py`
The locked test file with 11 tests covering all three rules, precedence, edge cases (exactly at limit, exactly 30 days old), and the check format.

### 2. `uv run pytest`
All tests including earlier modules, to confirm we haven't broken anything.

### 3. `uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012`
End-to-end test: file RC-14 (₹1,800 meal from 2026-12-08) as employee E012 (grade 3, limit ₹2,500), which should be approved automatically.

### 4. `uv run check.py`
Linting and code quality checks.

## What we will NOT do

- Not changing any other files (the given files in `claim_decision.py`, `claims_store.py`, etc. already work)
- Not modifying `tests/test_module4.py` (it's locked)
- Not adding extra validation beyond the three rules (the outer system in `claim_decision.py` handles the AUTO-001 guardrails like checking for order-giving text on receipts)
- Not optimizing for performance (the set-based duplicate check is already efficient)

## Work breakdown

This is one small unit of work: filling in a single function with straightforward logic (three if-checks, building one set, returning one dict). It should take one implementation turn.
