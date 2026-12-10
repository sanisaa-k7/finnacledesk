# Code Generation Plan - Module 2: RAG over the Handbook

## File 1: build_index.py

### Function: split_into_rules(text: str) → list[dict]

**Step 1: Find all rule headings**
- [x] Use `RULE_ID_PATTERN.finditer(text)` to find all matches
- [x] Convert iterator to list so we can look ahead to the next match
- [x] Return empty list if no matches found

**Why list conversion?** We need to know where the next rule starts to extract text boundaries. An iterator can't be indexed.

**Step 2: Extract each rule's data**
- [x] Loop through matches with index to get both current and next match
- [x] Extract rule_id from `match.group(1)` and title from `match.group(2)`
- [x] Find text_start: `match.end()` (end of heading line)
- [x] Find text_end: `matches[i+1].start()` if there's a next rule, else `len(text)`
- [x] Extract text: `text[text_start:text_end].strip()`

**Why .strip()?** The text between headings includes whitespace and newlines. Stripping gives us clean rule text without leading/trailing spaces.

**Step 3: Build the rule dict**
- [x] Create full_content: `f"{rule_id} {title}\n\n{text}"`
- [x] Build dict: `{"rule_id": rule_id, "title": title, "text": text, "full_content": full_content}`
- [x] Append to results list

**Why this full_content format?** The rule ID and title at the top help the embedding capture what the rule is about. When someone searches for "FIN-001" or "meals," this rule will match well.

**Step 4: Return results**
- [x] Return the list of rule dicts

---

## File 2: handbook_search.py

### Function: search(question: str) → list[dict]

**Step 1: Get the question vector**
- [x] Call `query_vector = embed_question(question)`
- [x] This turns the question into a list of floats (embedding)

**Why embed the question?** We need to compare the question's meaning to each rule's meaning. Embeddings put text into a numerical space where "close" means "similar meaning."

**Step 2: Get the Chroma collection**
- [x] Call `collection = open_collection()`
- [x] This opens the index we built with build_index.py

**Step 3: Query the collection**
- [x] Call `results = collection.query(query_embeddings=[query_vector], n_results=TOP_K)`
- [x] Chroma returns a dict with keys: ids, distances, metadatas

**Why n_results=TOP_K?** We only want the 5 most relevant rules, not all 12. This keeps the prompt to Gemini manageable.

**Step 4: Build passage dicts from results**
- [x] Check if results have any data (distances might be empty if index is empty)
- [x] Loop through results using index i from 0 to len(results['ids'][0])
- [x] For each result:
  - Extract rule_id from `results['ids'][0][i]`
  - Extract distance from `results['distances'][0][i]`
  - Extract metadata dict from `results['metadatas'][0][i]`
  - Calculate score: `max(0.0, min(1.0, 1 - distance))`
  - Build passage dict with rule_id, title, text, source from metadata, plus score

**Why [0][i] indexing?** Chroma's query returns a batch structure. We only sent one query, so results are in batch 0. The i-th result is at index i.

**Step 5: Return passages**
- [x] Return the list of passage dicts
- [x] They're already ordered best-first by Chroma

**Why no sorting?** Chroma returns results sorted by distance ascending (closest first), which matches our needs (best score first).

---

### Function: found_rule_ids(reply: str, passages: list[dict]) → list[str]

**Step 1: Build set of IDs the search found**
- [x] Extract rule_id from each passage: `found_ids = {p["rule_id"] for p in passages}`
- [x] This is a set for fast lookup

**Why a set?** We'll be checking "is this ID in found_ids?" many times. Set lookup is O(1), list lookup is O(n).

**Step 2: Find all rule IDs mentioned in the reply**
- [x] Use `RULE_ID.findall(reply)` to extract all IDs
- [x] This returns a list like ["FIN-001", "fin-003", "FIN-099"]

**Why findall?** The RULE_ID pattern uses word boundaries (\b), so it won't match partial strings like "AFIN-001".

**Step 3: Normalize and filter**
- [x] Convert each found ID to uppercase for consistent comparison
- [x] Keep only IDs that are in found_ids (the search results)

**Why uppercase?** The handbook uses uppercase (FIN-001), but Gemini might write "fin-001". Normalizing ensures we match correctly.

**Step 4: Deduplicate while preserving order**
- [x] Create empty result list
- [x] Create empty seen set
- [x] For each ID in the filtered list:
  - If ID not in seen: add to result and add to seen
  - If ID in seen: skip it (already added)
- [x] Return result

**Why this algorithm?** Simple `list(set(...))` would lose the reply's order. We want to show sources in the order Gemini mentioned them.

---

## Code Structure Summary

```python
# build_index.py
def split_into_rules(text: str) -> list[dict]:
    matches = list(RULE_ID_PATTERN.finditer(text))
    if not matches:
        return []
    
    rules = []
    for i, match in enumerate(matches):
        rule_id = match.group(1)
        title = match.group(2)
        
        text_start = match.end()
        text_end = matches[i+1].start() if i+1 < len(matches) else len(text)
        rule_text = text[text_start:text_end].strip()
        
        full_content = f"{rule_id} {title}\n\n{rule_text}"
        
        rules.append({
            "rule_id": rule_id,
            "title": title,
            "text": rule_text,
            "full_content": full_content
        })
    
    return rules


# handbook_search.py
def search(question: str) -> list[dict]:
    query_vector = embed_question(question)
    collection = open_collection()
    
    results = collection.query(
        query_embeddings=[query_vector],
        n_results=TOP_K
    )
    
    passages = []
    if results['ids'] and results['ids'][0]:
        for i in range(len(results['ids'][0])):
            metadata = results['metadatas'][0][i]
            distance = results['distances'][0][i]
            score = max(0.0, min(1.0, 1 - distance))
            
            passages.append({
                "rule_id": metadata["rule_id"],
                "title": metadata["title"],
                "text": metadata["text"],
                "source": metadata["source"],
                "score": score
            })
    
    return passages


def found_rule_ids(reply: str, passages: list[dict]) -> list[str]:
    found_ids = {p["rule_id"] for p in passages}
    
    mentioned = RULE_ID.findall(reply)
    
    result = []
    seen = set()
    for rule_id in mentioned:
        rule_id = rule_id.upper()
        if rule_id in found_ids and rule_id not in seen:
            result.append(rule_id)
            seen.add(rule_id)
    
    return result
```

## Verification After Implementation

After writing the code, I will:
1. Run `uv run pytest tests/test_module2.py` and verify all tests pass
2. Run `uv run build_index.py` and verify it ends with "Rules indexed: 12"
3. Run `uv run ask.py "What is my meal limit?" --as E012` and verify it cites FIN-001
4. Run `uv run ask.py "What does rule FIN-099 say?" --as E012` and verify no citation for FIN-099
5. Run `uv run check.py` and verify all checks pass

## Total Changes
- Approximately 55-60 lines of code
- Only the bodies of three functions
- No changes to imports, constants, or given helpers
- All existing code stays unchanged
