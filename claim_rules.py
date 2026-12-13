"""Module 4: the claim decision, in plain Python. No AI call, no files, no database.

claim_decision.py (given) gathers everything this function needs and calls it.
"""

import re
from datetime import date


def _normalize_vendor(vendor: str) -> str:
    """Normalize vendor name: lowercase, runs of whitespace reduced to single spaces."""
    return re.sub(r"\s+", " ", vendor.strip()).lower()


def decide_claim(claim: dict, rules: dict, earlier_claims: list[dict], today: date) -> dict:
    """Decide one confirmed claim with three rules.

    claim: employee_id, grade (a text such as "3", or "" if unknown), vendor,
           expense_date (YYYY-MM-DD), amount (rupees, a number).
    rules: {"meal_limit": {"1": 1500.0, "2": 2000.0, "3": 2500.0}, "max_age_days": 30}
    earlier_claims: this employee's claims already on file, each with vendor and expense_date.
    today: the course's business date.

    The three rules, in this order:
    - FIN-001 meal limit: amount at or under the limit for the employee's grade passes.
    - FIN-003 deadline: an expense at most max_age_days old passes (30 days passes, 31 fails).
    - FIN-008 duplicate: refused if an earlier claim has the same vendor and date. Vendors match
      ignoring capitals and extra spaces ("Cafe  Aroma" is "CAFE AROMA"). Build a set of
      (vendor, date) pairs from earlier_claims, so each check is one lookup.

    Return {"decision": ..., "decided_by": ..., "checks": [...]}:
    - "refused" with decided_by "FIN-008" if a duplicate, else "FIN-003" if past the deadline;
    - "approved" with decided_by "AUTO-001" only if all three rules pass;
    - otherwise "manager_review" with decided_by "" (for example over the meal limit, or no
      limit known for the grade): anything not clearly fine goes to a person, never to approval.
    Each check is {"rule_id": ..., "name": ..., "checked": "<what was compared>", "passed": True/False}.
    """
    # Step 2: Parse expense_date to a date object
    expense_date = date.fromisoformat(claim["expense_date"])
    
    # Step 3: Build duplicate-check set
    duplicate_set = {
        (_normalize_vendor(earlier["vendor"]), earlier["expense_date"])
        for earlier in earlier_claims
    }
    
    # Initialize checks list
    checks = []
    
    # Step 4: Check FIN-001 (meal limit)
    grade = claim["grade"]
    amount = float(claim["amount"])
    meal_limits = rules["meal_limit"]
    
    if grade and grade in meal_limits:
        limit = meal_limits[grade]
        fin001_passed = amount <= limit
        checked_msg = f"₹{amount:,.2f} against the grade {grade} limit of ₹{limit:,.2f}"
    else:
        fin001_passed = False
        limit_str = ", ".join(f"{g}: ₹{l:,.2f}" for g, l in sorted(meal_limits.items()))
        checked_msg = f"Grade '{grade}' not found in meal limits ({limit_str})"
    
    checks.append({
        "rule_id": "FIN-001",
        "name": "Meal expense within grade limit",
        "checked": checked_msg,
        "passed": fin001_passed
    })
    
    # Step 5: Check FIN-003 (deadline)
    max_age_days = rules["max_age_days"]
    age_days = (today - expense_date).days
    fin003_passed = age_days <= max_age_days
    
    checks.append({
        "rule_id": "FIN-003",
        "name": "Submitted within deadline",
        "checked": f"{claim['expense_date']} is {age_days} days old (limit: {max_age_days} days)",
        "passed": fin003_passed
    })
    
    # Step 6: Check FIN-008 (duplicate)
    normalized_vendor = _normalize_vendor(claim["vendor"])
    is_duplicate = (normalized_vendor, claim["expense_date"]) in duplicate_set
    fin008_passed = not is_duplicate
    
    if is_duplicate:
        checked_msg = f"{claim['vendor']} on {claim['expense_date']}: found in earlier claims"
    else:
        checked_msg = f"{claim['vendor']} on {claim['expense_date']}: not in earlier claims"
    
    checks.append({
        "rule_id": "FIN-008",
        "name": "No duplicate claim",
        "checked": checked_msg,
        "passed": fin008_passed
    })
    
    # Step 7: Determine decision based on precedence
    if not fin008_passed:
        return {"decision": "refused", "decided_by": "FIN-008", "checks": checks}
    elif not fin003_passed:
        return {"decision": "refused", "decided_by": "FIN-003", "checks": checks}
    elif not fin001_passed:
        return {"decision": "manager_review", "decided_by": "", "checks": checks}
    else:
        return {"decision": "approved", "decided_by": "AUTO-001", "checks": checks}
