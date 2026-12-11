# Requirement Verification Questions: Module 4

## Question 1: Duplicate detection scope
When checking for duplicates (FIN-008), should `decide_claim()` compare only within the employee's own earlier claims, or across all employees' claims?

**Options:**
A. Only the employee's own claims (using the `earlier_claims` argument which is already filtered by employee_id)
B. Across all employees in the company
C. Within the employee's department
D. Other (please describe)

**Recommended:** A — The function signature shows `earlier_claims` is already filtered to this employee's claims by the caller (`claim_decision.py`), and the docstring says "this employee's claims already on file".

[Answer]: A
Only this employee's earlier claims are passed in. A duplicate means same vendor and same expense date. Build a set of (vendor, date) pairs once from earlier_claims, then look up each claim in that set, so it stays fast with many claims.

---

## Question 2: Vendor normalization details
The rules say to compare vendors "ignoring capitals and extra spaces". Should we also handle other common variations like punctuation differences?

**Options:**
A. Only capitals and spaces: "Cafe  Aroma" matches "CAFE AROMA"
B. Also strip punctuation: "Cafe-Aroma" matches "Cafe Aroma"
C. Also handle common abbreviations: "Corp" matches "Corporation"
D. Other (please describe)

**Recommended:** A — The docstring's example shows only capitals and spaces, and handling more would add complexity without test coverage.

[Answer]: A
Ignore capitals and extra spaces when comparing vendors (uppercase it and collapse extra spaces). Nothing else is changed. Compare dates as datetime.date, not text.

---

## Question 3: Exact deadline calculation
The rule says "at most max_age_days old" (30 days). If today is Dec 9 and the expense is Nov 9, is that 30 days (passes) or 31 days?

**Options:**
A. Count full days between dates: Nov 9 to Dec 9 is 30 days (passes), Nov 8 to Dec 9 is 31 days (fails)
B. Count from midnight: same day is 0 days, one day later is 1 day
C. Use calendar math: one month back is always acceptable
D. Other (please describe)

**Recommended:** A — The test shows Nov 9 (30 days before Dec 9) passes and Nov 8 (31 days) is refused, confirming we count the number of days between dates.

[Answer]: A
Age in days is the course date (today) minus the expense date, both as datetime.date. 30 days old passes. 31 days old fails and is refused under FIN-003.


---

## Question 4: Multiple rule failures
If a claim fails both the duplicate check (FIN-008) and the deadline (FIN-003), which `decided_by` value should be returned?

**Options:**
A. The first rule that failed in the order: duplicates (FIN-008) wins
B. The most severe: duplicates (FIN-008) wins as it suggests possible fraud
C. All failed rules listed together
D. Other (please describe)

**Recommended:** B — The test `test_a_duplicate_wins_over_the_deadline` explicitly checks that FIN-008 is returned when both fail, and duplicates are checked last in the rule order, so they take precedence.

[Answer]: B
Always record all three checks (FIN-001, FIN-003, FIN-008). If a claim is both a duplicate and late, it is refused under FIN-008.


---

## Question 5: Grade edge cases
If the grade is an empty string "", or not found in the meal_limit dictionary, should the function:

**Options:**
A. Send to manager_review (as "not clearly fine")
B. Refuse the claim
C. Use a default limit
D. Other (please describe)

**Recommended:** A — The docstring says "anything not clearly fine goes to a person, never to approval", and the test `test_no_known_limit_for_the_grade_goes_to_the_manager` confirms manager_review is the right answer.

[Answer]: A
Over the limit, or a grade with no limit on the rule card, or anything unclear goes to manager_review, never approved. Exactly at the limit passes. Rs 1 over goes to manager_review.

---

## Question 6: Check structure details
Each check must record `rule_id`, `name`, `checked`, and `passed`. What level of detail should the `checked` field contain?

**Options:**
A. Human-readable description: "₹2,600 against the grade 3 limit of ₹2,500"
B. Just the values: "2600, 2500"
C. Technical format: "claim.amount=2600 <= rules.meal_limit[grade]=2500"
D. Other (please describe)

**Recommended:** A — The test `test_each_check_says_what_was_compared` only requires that `checked` is a truthy string, but human-readable text matches the existing pattern in `claim_decision.py` and helps with debugging.

[Answer]: A
A. Each check has a plain-words description with whole rupees and commas, for example: "₹1,200 against the grade 3 limit of ₹2,500". When all three checks pass, decided_by is AUTO-001.

---

## Assumptions

1. **Date format:** The `expense_date` in the claim dict is a string in YYYY-MM-DD format that needs to be parsed to a `date` object for comparison with `today`.

2. **Earlier claims format:** Each item in `earlier_claims` has at least `vendor` (string) and `expense_date` (string in YYYY-MM-DD format).

3. **Amount type:** The `amount` in the claim dict is already a number (int or float), not a string.

4. **Rule order:** The three rules are checked in the order listed (FIN-001, FIN-003, FIN-008), and all three are checked even if earlier ones fail, so the checks list always has three items.

5. **Case sensitivity:** "Grade" values in the rules dict use string keys exactly as they appear in the employees.csv file ("1", "2", "3").
