# Requirements: Module 4 — decide_claim()

## Goal

Implement `decide_claim()` in `claim_rules.py`: a pure Python function that applies three financial policy rules to decide whether an expense claim is approved, refused, or needs manager review. The function must be testable without AI calls, file access, or database queries, because code that decides on money must be verifiable and cannot be talked into a wrong decision.

## Functional Requirements

### FR1: Apply FIN-001 meal limit by grade
Check that the claim amount is at or below the meal limit for the employee's grade. Grades 1, 2, and 3 have limits of ₹1,500, ₹2,000, and ₹2,500. If the grade is unknown or not in the rules, the claim goes to manager review.

**Test:** A grade 3 employee claiming ₹2,500 passes. A grade 3 employee claiming ₹2,501 goes to manager_review.

### FR2: Apply FIN-003 30-day deadline
Check that the expense date is at most 30 days before today. Count the number of days between dates: an expense 30 days old passes, 31 days old is refused with `decided_by` set to "FIN-003".

**Test:** With today as Dec 9, 2026, an expense dated Nov 9 (30 days) passes. An expense dated Nov 8 (31 days) is refused by FIN-003.

### FR3: Apply FIN-008 duplicate detection
Refuse the claim if an earlier claim from the same employee has the same vendor and expense date. Vendors match ignoring capitals and extra spaces: "Cafe  Aroma" matches "CAFE AROMA". Build a set of (normalized_vendor, date) pairs once from `earlier_claims` for fast lookup.

**Test:** An earlier claim with vendor "CAFE AROMA" on 2026-12-07 makes a new claim for "Cafe  Aroma " on the same date a duplicate, refused with `decided_by` set to "FIN-008".

### FR4: Return structured decision with checks
Return a dict with `decision`, `decided_by`, and `checks`. Decision is "refused" if FIN-008 or FIN-003 fails, "approved" (with `decided_by` "AUTO-001") if all three rules pass, or "manager_review" (with `decided_by` empty) if the claim is not clearly fine. Each check records `rule_id`, `name`, `checked` (a human-readable comparison), and `passed` (boolean).

**Test:** Every call returns three checks in order (FIN-001, FIN-003, FIN-008), each with all four fields populated.

### FR5: Prioritize duplicate over deadline
If both FIN-008 and FIN-003 fail, return FIN-008 as `decided_by`, because a duplicate suggests possible fraud and is the more serious issue.

**Test:** A claim that is both a duplicate and past the deadline returns `decided_by` "FIN-008".

## Guardrails

**G1: No I/O in decision logic**  
`decide_claim()` performs no AI calls, file reads, database queries, or clock access. Everything needed arrives as arguments. This makes the function deterministic, testable, and immune to prompt injection.  
**Enforcement:** The function signature accepts only plain Python data types (dict, list, date). Tests run without keys, files, or database setup.

**G2: Unsafe claims never reach auto-approval**  
Any claim that is not clearly fine goes to `manager_review`, never `approved`. Over the limit, unknown grade, or any ambiguity requires human review.  
**Enforcement:** The function returns "manager_review" with empty `decided_by` for edge cases. Only claims passing all three rules return "approved".

**G3: Date comparison uses date objects, not strings**  
Dates are compared as `datetime.date` objects, not as strings, to avoid incorrect ordering (e.g., "2026-11-8" sorting after "2026-11-10" as text).  
**Enforcement:** Parse `expense_date` strings to `date` objects before arithmetic and comparison.

## Testing

- **FIN-001 meal limit:** Test exact limit (₹2,500 for grade 3 passes), one rupee over (₹2,501 goes to manager_review), and unknown grade (manager_review).
- **FIN-003 deadline:** Test 30 days old (passes) and 31 days old (refused by FIN-003).
- **FIN-008 duplicates:** Test same vendor and date (refused), same vendor different date (passes), and vendor matching with different capitals/spacing.
- **Check structure:** Verify each check has `rule_id`, `name`, `checked`, and `passed`, with truthy `checked` text.
- **Multiple failures:** Test that FIN-008 wins when both duplicate and deadline fail.
- **Integration:** Run the full flow with `ask.py --receipt receipts/RC-14.png --as E012` and confirm, then verify the decision returns "approved" with AUTO-001.
