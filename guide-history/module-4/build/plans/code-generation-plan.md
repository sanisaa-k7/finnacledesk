# Code Generation Plan: Module 4

## Steps

### Step 1: Import datetime.date if not already imported
- [x] Check the existing imports in `claim_rules.py`
- [x] Confirm `from datetime import date` is present (it already is)

### Step 2: Parse the expense_date string to a date object
- [x] Convert `claim["expense_date"]` from string (YYYY-MM-DD) to `datetime.date` using `date.fromisoformat()`
- [x] Store in a variable for use in checks

### Step 3: Build the duplicate detection set
- [x] Create a set of (normalized_vendor, date) pairs from `earlier_claims`
- [x] Normalize each vendor by converting to lowercase and collapsing multiple spaces: `" ".join(vendor.lower().split())`
- [x] Parse each expense_date in earlier_claims to a date object

### Step 4: Check FIN-001 meal limit
- [x] Get the meal limit for the employee's grade from `rules["meal_limit"].get(claim["grade"])`
- [x] If no limit found (grade unknown or not in dict), mark as failed
- [x] If limit found, compare `claim["amount"] <= limit`
- [x] Build the check dict with rule_id "FIN-001", name "Meal limit for grade", checked description, and passed boolean

### Step 5: Check FIN-003 deadline
- [x] Calculate days between expense_date and today: `(today - expense_date).days`
- [x] Check if days <= `rules["max_age_days"]` (30)
- [x] Build the check dict with rule_id "FIN-003", name "Expense within deadline", checked description, and passed boolean

### Step 6: Check FIN-008 duplicate
- [x] Normalize the claim's vendor the same way: `" ".join(claim["vendor"].lower().split())`
- [x] Look up `(normalized_vendor, expense_date)` in the earlier_claims set
- [x] Build the check dict with rule_id "FIN-008", name "Not a duplicate", checked description, and passed boolean

### Step 7: Determine the decision and decided_by
- [x] If FIN-008 failed (duplicate found), return decision "refused" with decided_by "FIN-008"
- [x] Else if FIN-003 failed (past deadline), return decision "refused" with decided_by "FIN-003"
- [x] Else if FIN-001 failed (over limit or no limit), return decision "manager_review" with decided_by ""
- [x] Else all three passed, return decision "approved" with decided_by "AUTO-001"

### Step 8: Return the result dict
- [x] Build and return `{"decision": ..., "decided_by": ..., "checks": [fin001_check, fin003_check, fin008_check]}`
- [x] Ensure checks list has exactly three items in order: FIN-001, FIN-003, FIN-008

## Implementation Notes

- **Vendor normalization:** Use `" ".join(vendor.lower().split())` to handle both capitals and multiple spaces in one operation. `split()` without arguments splits on any whitespace and removes empty strings, then `join()` with a single space puts it back together normalized.

- **Date comparison:** Always use `date` objects, never strings. `date.fromisoformat("2026-12-07")` parses YYYY-MM-DD format.

- **Check descriptions:** Make them human-readable for debugging. Example: `"₹2,600 against the grade 3 limit of ₹2,500"` or `"31 days old, deadline is 30 days"`.

- **Decision priority:** Duplicate (FIN-008) wins over deadline (FIN-003) when both fail, as specified in the requirements and confirmed by the test.
