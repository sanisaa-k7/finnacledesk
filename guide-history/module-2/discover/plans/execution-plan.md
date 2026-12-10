# Execution Plan - Module 2: RAG over the Handbook

## What We're Building
Three functions that enable retrieval-augmented generation: parsing the handbook into rules, searching for relevant rules by similarity, and filtering out hallucinated rule IDs.

## Files to Change
1. **`build_index.py`** - Implement `split_into_rules(text)` to parse the handbook
2. **`handbook_search.py`** - Implement `search(question)` and `found_rule_ids(reply, passages)`

## Files That Stay Locked
- `build_index.py` - everything except `split_into_rules()` (download, cleaning, embedding, Chroma storage)
- `handbook_search.py` - `open_collection()` and `embed_question()` helpers
- `handler.py` - the RAG flow that calls our functions
- `main.py` - the FastAPI server
- `ask.py` - the CLI tool
- `check.py` - the validation script
- `ui/` - the chat page UI
- `tests/test_module2.py` - the test suite (locked, can't change)
- `pyproject.toml` - dependencies and versions
- `handbook/finance-policy.md` - the saved handbook

## Tests to Write
None. The test file `tests/test_module2.py` is given and locked. It has 7 tests:
1. `test_the_handbook_splits_into_its_12_rules` - checks we get exactly 12 rules
2. `test_each_rule_has_its_id_title_and_text` - verifies FIN-001's boundaries
3. `test_the_closest_rule_comes_first` - checks search ordering
4. `test_passages_are_best_first_with_all_their_fields` - verifies scores and fields
5. `test_only_rule_ids_the_search_found_are_kept` - checks filtering logic
6. `test_a_made_up_rule_is_never_shown_as_a_source` - end-to-end hallucination prevention
7. `test_live_the_meal_question_finds_fin_001` - real search (skipped unless RUN_LIVE=1)

## Implementation Approach

### Function 1: split_into_rules(text)

**Input:** The cleaned handbook markdown as a string  
**Output:** List of 12 rule dicts

**Algorithm:**
1. Use `RULE_ID_PATTERN.finditer(text)` to find all rule headings
2. For each match, extract rule_id (group 1) and title (group 2)
3. Find the text start (end of the heading line) and text end (start of next heading or EOF)
4. Extract and trim the text between those positions
5. Build full_content as f"{rule_id} {title}\n\n{text}"
6. Append dict with rule_id, title, text, full_content to results

**Key insight:** We need both the match position and the next match position to know where each rule's text ends. We'll iterate through matches keeping track of the current and next position.

### Function 2: search(question)

**Input:** A question string  
**Output:** List of up to TOP_K passage dicts, best first

**Algorithm:**
1. Call `embed_question(question)` to get the query vector
2. Call `open_collection()` to get the Chroma collection
3. Query the collection with `collection.query(query_embeddings=[query_vector], n_results=TOP_K)`
4. Chroma returns: ids, distances, metadatas
5. For each result (up to TOP_K):
   - Calculate score = max(0.0, min(1.0, 1 - distance))
   - Build passage dict with rule_id, title, text, source from metadata, plus score
6. Return passages (already ordered by Chroma best-first)

**Key insight:** Chroma's query() returns results already sorted by distance (closest first). We just need to convert distances to scores and package the metadata.

### Function 3: found_rule_ids(reply, passages)

**Input:** Gemini's reply string, list of passage dicts from search  
**Output:** List of rule IDs that appear in both, in reply order

**Algorithm:**
1. Extract rule IDs from passages: `found_ids = {p["rule_id"] for p in passages}` (a set)
2. Find all rule IDs mentioned in reply: `RULE_ID.findall(reply)` (may have duplicates, mixed case)
3. Normalize to uppercase and filter: keep only IDs that are in found_ids
4. Deduplicate while preserving order: iterate through, add to result only if not already added
5. Return the filtered, deduplicated list

**Key insight:** We're doing set intersection (reply IDs ∩ found IDs), but preserving the reply's order. A simple `list(set(x))` would lose order.

## What We're NOT Building
- Embedding generation (given in build_index.py and handbook_search.py)
- Chroma setup and configuration (given in build_index.py)
- The RAG flow in handler.py (given, calls our functions)
- Markdown cleaning (given in build_index.py)
- Download logic (given in build_index.py)
- UI changes (the citations display is already built)
- Conversation history (not needed for Module 2)
- Reranking or hybrid search (simple vector search is sufficient)

## Validation Steps
1. Run `uv run pytest tests/test_module2.py` - all tests pass (live test skipped)
2. Run `uv run build_index.py` - should end with "Rules indexed: 12"
3. Run `uv run ask.py "What is my meal limit?" --as E012` - should cite FIN-001
4. Run `uv run ask.py "What does rule FIN-099 say?" --as E012` - should show no citation for FIN-099
5. Run `uv run check.py` - all checks pass
6. Test through the web UI: POST /api/chat with a finance question

## Estimated Scope
Three small functions:
- `split_into_rules()`: ~20-25 lines (regex matching, string slicing)
- `search()`: ~15-20 lines (call helpers, query Chroma, build dicts)
- `found_rule_ids()`: ~10-15 lines (regex findall, set operations, deduplication)

Total: approximately 50-60 lines of code. Single unit of work.

## Dependencies
All dependencies already installed:
- `chromadb==1.5.9` (vector database)
- `google-genai` (embedding model)
- `langsmith` (tracing, already set up)

No new dependencies needed.
