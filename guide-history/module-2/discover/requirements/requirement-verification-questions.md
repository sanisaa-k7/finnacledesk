# Requirements Verification Questions - Module 2

## Question 1: Handling malformed or missing rule headings
If the handbook has text before the first rule heading, or between headings that doesn't match the pattern, should we:

A) Ignore that text completely - only extract rules with valid headings _(recommended)_
B) Create a special "UNCLASSIFIED" rule for unmatched text
C) Raise an error and stop processing
D) Other (please describe)

**Why A is recommended:** The task says "one passage per rule" and rules are defined by the RULE_ID_PATTERN. The handbook has an introduction before the rules, and that's not a rule. Keeping only valid rules makes the index clean and predictable.

[Answer]: A

## Question 2: Rule text boundaries
When extracting a rule's text, should we:

A) Take everything from after the heading line to just before the next heading (or end of file), with leading/trailing whitespace trimmed _(recommended)_
B) Include the heading line itself in the text
C) Stop at the next blank line instead of the next heading
D) Other (please describe)

**Why A is recommended:** The task says "A rule's text runs from the end of its heading to the start of the next heading." This means the heading itself is separate (we extract rule_id and title from it), and the text is what follows until the next rule starts.

[Answer]: A

---

## Question 3: Score calculation from Chroma distances
Chroma returns cosine distances. The score we return should be:

A) `max(0.0, min(1.0, 1 - distance))` - clamp to [0, 1] after subtracting from 1 _(recommended)_
B) Simply `1 - distance` without clamping
C) The raw distance from Chroma
D) Other (please describe)

**Why A is recommended:** The task says "1 minus the cosine distance that Chroma returns, kept between 0 and 1." Cosine distances are normally in [0, 2], so 1-distance could theoretically go negative or above 1. Clamping ensures scores stay in the valid [0, 1] range.

[Answer]: A

---

## Question 4: Ordering search results
When returning TOP_K passages, should they be:

A) Ordered by score descending (best match first) _(recommended)_
B) Ordered by score ascending (worst match first)
C) Ordered by rule_id alphabetically
D) Other (please describe)

**Why A is recommended:** The task explicitly says "best first" and the test checks this: "passages[0] should be the closest rule." Best match means highest score (closest to 1.0).

[Answer]: A

---

## Question 5: found_rule_ids() duplicate handling
If a reply mentions the same rule ID multiple times (e.g., "FIN-001 covers meals (see FIN-001 again)"), should the returned list:

A) Include each rule ID only once, in the order it first appears _(recommended)_
B) Include duplicates every time the reply mentions the ID
C) Return only unique IDs in alphabetical order
D) Other (please describe)

**Why A is recommended:** The task says "in the order the reply first names them." The word "first" implies we track the first occurrence. Returning duplicates would confuse the citations UI. Alphabetical would lose the reply's order.

[Answer]: A

---

## Question 6: found_rule_ids() case sensitivity
When matching rule IDs in the reply, should we:

A) Match case-insensitively (FIN-001, fin-001, Fin-001 all match) _(recommended)_
B) Match case-sensitively (only FIN-001 matches)
C) Normalize reply to uppercase before matching
D) Other (please describe)

**Why A is recommended:** The RULE_ID pattern in handbook_search.py is `r"\b[A-Z]+-\d{3}\b"` which matches uppercase, but Gemini might vary case in its reply. Being case-insensitive is more robust. We can normalize found IDs to uppercase to match the handbook format.

[Answer]: A

---

## Assumptions

1. **The handbook format is stable.** Each rule has a heading like `### **FIN-001 Meals**` that RULE_ID_PATTERN matches. The 12 rules in the saved handbook are representative.

2. **Chroma is configured correctly.** build_index.py sets up the collection with cosine distance metric ("hnsw:space": "cosine").

3. **The embedding model is consistent.** Both build_index.py and handbook_search.py use "gemini-embedding-2" with appropriate task types (RETRIEVAL_DOCUMENT for indexing, RETRIEVAL_QUERY for searching).

4. **TOP_K is sufficient.** Returning 5 passages (the current TOP_K value) gives enough context for most questions.

5. **Rule IDs are unique.** Each rule in the handbook has a distinct ID. No two rules share the same ID.

6. **The search returns at most TOP_K results.** Even if Chroma could return more, we limit to TOP_K to keep prompts manageable.

7. **Empty searches are possible.** If the index is empty or the query fails, search() should return an empty list rather than raising an error.

8. **Gemini's replies may contain rule IDs in various formats.** The reply might say "FIN-001", "fin-001", or even "Rule FIN-001" or "per FIN-001". The RULE_ID regex pattern extracts word-boundary IDs.
