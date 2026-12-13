# Execution Plan: Module 2

## Files to Change

### 1. `build_index.py`
**Function to implement:** `split_into_rules(text: str) -> list[dict]`

**What it does:** Parses the cleaned handbook markdown to extract individual rules.

**Implementation approach:**
- Use `RULE_ID_PATTERN.finditer(text)` to find all rule headings with their positions
- For each match, extract `rule_id` (group 1) and `title` (group 2)
- Slice the text from the end of one heading to the start of the next heading
- Build `full_content` as `f"{rule_id} {title}\n\n{text}"`
- Return list of dicts with keys: `rule_id`, `title`, `text`, `full_content`

**Edge case:** The last rule's text runs to the end of the handbook (no next heading).

---

### 2. `handbook_search.py` 
**Function to implement:** `search(question: str) -> List[dict]`

**What it does:** Finds the TOP_K most semantically similar passages to the question.

**Implementation approach:**
- Call `embed_question(question)` to get the question vector
- Call `open_collection()` to get the ChromaDB collection
- Call `collection.query(query_embeddings=[question_vector], n_results=TOP_K)`
- Extract results: ids, distances, metadatas from the query response
- Build passage dicts with metadata fields plus `score = max(0, min(1, 1 - distance))`
- Return passages sorted by score descending (best first)

**Edge case:** Clamp score to [0, 1] using `max(0, min(1, ...))`.

---

### 3. `handbook_search.py`
**Function to implement:** `found_rule_ids(reply: str, passages: List[dict]) -> List[str]`

**What it does:** Filters the rule IDs mentioned in the reply to only those that the search found.

**Implementation approach:**
- Build a set of rule IDs from passages: `found_ids = {p["rule_id"] for p in passages}`
- Use `RULE_ID.findall(reply)` to extract all rule ID mentions from the reply
- Keep only IDs that are in `found_ids`, preserving order of first appearance
- Remove duplicates while maintaining order (use a seen set while iterating)
- Return the filtered list

**Edge case:** If the reply mentions no rule IDs, or none match the found set, return empty list.

---

## Tests to Write

**No new test files needed.** The existing `tests/test_module2.py` covers all three functions:
- `test_the_handbook_splits_into_its_12_rules()` - tests `split_into_rules()` returns 12 rules
- `test_each_rule_has_its_id_title_and_text()` - tests rule content boundaries
- `test_the_closest_rule_comes_first()` - tests `search()` ranking
- `test_passages_are_best_first_with_all_their_fields()` - tests `search()` output structure
- `test_only_rule_ids_the_search_found_are_kept()` - tests `found_rule_ids()` filtering
- `test_a_made_up_rule_is_never_shown_as_a_source()` - tests end-to-end with handler

---

## What We Will NOT Do

1. **Not changing the given functions:** `open_collection()`, `embed_question()`, `embed_passages()`, `build_index()`, or anything in `handler.py`

2. **Not adding error handling in search():** The missing index error from `open_collection()` propagates naturally—we don't catch it

3. **Not adding configuration:** TOP_K stays at 5, the RULE_ID pattern is fixed, ChromaDB settings are unchanged

4. **Not optimizing embeddings:** Using Gemini's embedding model as-is with the given task types (RETRIEVAL_DOCUMENT and RETRIEVAL_QUERY)

5. **Not adding features:** No caching, no filtering by score threshold, no relevance feedback—just the three required functions

---

## Verification Steps

After implementation:

1. **Unit tests:** `uv run pytest tests/test_module2.py` (all pass except the live test which is skipped without RUN_LIVE=1)

2. **Build index:** `uv run build_index.py` ends with "Rules indexed: 12"

3. **End-to-end test 1:** `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001

4. **End-to-end test 2:** `uv run ask.py "What does rule FIN-099 say?" --as E012` shows no citation for FIN-099

5. **Code quality:** `uv run check.py` passes all checks

---

## Order of Work

1. First: `split_into_rules()` in `build_index.py` - needed to build the index
2. Second: `search()` in `handbook_search.py` - needed for queries to work
3. Third: `found_rule_ids()` in `handbook_search.py` - needed for citation filtering

This order allows incremental testing: after step 1, we can build the index; after step 2, we can search it; after step 3, the full flow works.
