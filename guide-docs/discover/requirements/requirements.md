# Requirements - Module 2: RAG over the Handbook

## Goal
Implement three functions to enable retrieval-augmented generation (RAG) over the Finance handbook: split the handbook into searchable rules, search for relevant rules by semantic similarity, and ensure only real rule IDs (never hallucinated ones) appear as sources.

## Functional Requirements

### FR1: Split handbook into rules (split_into_rules)
**What:** Parse the handbook markdown to extract exactly 12 rules, each with its rule ID, title, text, and full_content for embedding.

**How:** 
- Use the given `RULE_ID_PATTERN` regex to find headings like `### **FIN-001 Meals**`
- Extract rule_id (group 1: "FIN-001") and title (group 2: "Meals") from each match
- Extract text from the end of the heading line to the start of the next heading (or end of file)
- Trim leading/trailing whitespace from the text
- Build full_content as `f"{rule_id} {title}\n\n{text}"` - this is what gets embedded
- Ignore any text before the first rule or between rules that doesn't match the pattern

**Why this matters:** Each rule becomes one searchable passage. If we extract wrong text boundaries, a rule might "swallow" the next one, or we might index the introduction as a rule. The full_content format ensures the embedding captures both the rule ID and its content, so searches can match on either.

**Test:** `test_the_handbook_splits_into_its_12_rules` checks we get exactly 12 rules with valid IDs; `test_each_rule_has_its_id_title_and_text` verifies FIN-001's text contains "2,500" but not "FIN-003".

### FR2: Search by semantic similarity (search)
**What:** Given a question, return the TOP_K (5) most relevant handbook passages, ordered best match first, each with a similarity score from 0 to 1.

**How:**
- Call `embed_question(question)` to turn the question into a vector using Gemini's embedding model
- Call `open_collection()` to get the Chroma collection (pre-built by build_index.py)
- Query the collection with the question vector, requesting TOP_K results
- For each result, calculate score as `max(0.0, min(1.0, 1 - distance))` where distance is Chroma's cosine distance
- Build a dict for each passage with: rule_id, title, text, source (from metadata), and score
- Return passages ordered by score descending (highest first)

**Why this matters:** Cosine similarity measures how "close" the question's meaning is to each rule. A score near 1.0 means the question and rule are about the same topic. Returning the best matches first ensures Gemini gets the most relevant context. Clamping to [0, 1] handles edge cases where distances might be unusual.

**Test:** `test_the_closest_rule_comes_first` verifies the fake embedder points to FIN-003, and that rule appears first; `test_passages_are_best_first_with_all_their_fields` checks scores are descending and all fields are present.

### FR3: Filter to real rule IDs (found_rule_ids)
**What:** Given Gemini's reply and the passages the search found, return only the rule IDs that (1) the reply mentions AND (2) the search actually found. This prevents showing made-up rule IDs like FIN-099 as sources.

**How:**
- Extract all rule IDs mentioned in the reply using the RULE_ID regex pattern (case-insensitive)
- Normalize found IDs to uppercase
- Build a set of rule IDs that the search returned (from passages[]["rule_id"])
- Keep only IDs that appear in both the reply and the search results
- Return them in the order they first appear in the reply (deduplicated)

**Why this matters:** Gemini sometimes "hallucinates" rule IDs that don't exist. If we show FIN-099 as a source when the search never found it, the finance team can't verify the answer. This is a critical trust requirement: sources must be traceable back to the real handbook.

**Test:** `test_only_rule_ids_the_search_found_are_kept` verifies FIN-099 is filtered out even if the reply mentions it; `test_a_made_up_rule_is_never_shown_as_a_source` runs the full flow end-to-end.

## Guardrails

### G1: Never show hallucinated rule IDs as sources
**What must never happen:** A rule ID that the search didn't find must never appear in the citations list shown to the user.

**How we enforce it:** 
- `found_rule_ids()` is a pure Python function (no AI call) that filters IDs against the passages list
- Handler.py builds citations only from IDs that `found_rule_ids()` returns
- Tests explicitly check that FIN-099 (which doesn't exist) is never shown as a source

**Test:** `test_a_made_up_rule_is_never_shown_as_a_source` verifies the end-to-end behavior.

### G2: Rule text boundaries are correct
**What must never happen:** One rule must not "swallow" the next rule's text.

**How we enforce it:** 
- Text extraction stops at the next heading that matches RULE_ID_PATTERN
- Tests verify FIN-001's text doesn't contain "FIN-003"

**Test:** `test_each_rule_has_its_id_title_and_text` checks FIN-001's boundaries.

### G3: Don't modify given code
**What must never happen:** No changes to the given helpers (download, embedding, open_collection, embed_question), handler.py, main.py, ui/, or the locked test file.

**How we enforce it:** Execution plan lists only the three functions we're implementing.

**Test:** Visual inspection and execution plan checklist.

## Return Value Contracts

### split_into_rules(text: str) → list[dict]
Returns a list of dicts, one per rule, in handbook order:
```python
{
    "rule_id": str,       # e.g., "FIN-001"
    "title": str,         # e.g., "Meals"
    "text": str,          # The rule's body text, trimmed
    "full_content": str   # "{rule_id} {title}\n\n{text}"
}
```

### search(question: str) → list[dict]
Returns up to TOP_K dicts, best match first:
```python
{
    "rule_id": str,    # e.g., "FIN-001"
    "title": str,      # e.g., "Meals"
    "text": str,       # The rule's body text
    "source": str,     # e.g., "FinWorks Finance Policy"
    "score": float     # 0.0 to 1.0, higher is better
}
```

### found_rule_ids(reply: str, passages: list[dict]) → list[str]
Returns a list of rule IDs (strings like "FIN-001"), deduplicated, in the order the reply first mentions them.

## Success Criteria

The module is complete when:

1. All tests in `tests/test_module2.py` pass (live test skipped unless `RUN_LIVE=1`)
2. `uv run build_index.py` ends with "Rules indexed: 12"
3. `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001, and citations list only rules the reply names
4. `uv run ask.py "What does rule FIN-099 say?" --as E012` shows no citation for FIN-099
5. `uv run check.py` passes all checks
6. No API keys in staged files

---

**Scope:** This module implements only the three parsing/search/filtering functions. It does not change the embedding model, the Chroma configuration, the handler's RAG flow, or the UI. Those are given and working.

## How RAG Works (Educational Context)

**Retrieval-Augmented Generation** means:
1. **Index time:** Split documents into passages, turn each into a vector (embedding), store in a vector database
2. **Query time:** Turn the question into a vector, find the nearest passage vectors (retrieval), give those passages to the LLM
3. **Generation:** The LLM generates an answer based on the retrieved passages, not from its training memory

**Why it matters:** 
- Gemini was trained on public internet data, not FinWorks' private handbook
- Retrieving the actual rules ensures answers are grounded in the company's current policies
- Showing sources lets the finance team verify every answer
