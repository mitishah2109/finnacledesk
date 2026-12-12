# Code Generation Plan: Module 2

## Step 1: Implement `split_into_rules()` in `build_index.py`
- [x] Find all rule headings using `RULE_ID_PATTERN.finditer(text)`
- [x] Extract positions, rule IDs, and titles from matches
- [x] For each rule, slice text from end of its heading to start of next heading (or end of text for last rule)
- [x] Strip whitespace from each rule's text
- [x] Build `full_content` as `f"{rule_id} {title}\n\n{text}"`
- [x] Return list of dicts with keys: `rule_id`, `title`, `text`, `full_content`

**Why this approach:** Using `finditer()` gives us both the matched text and its position in the original string. We can then use those positions to slice out each rule's content. This ensures text stops at the next heading, preventing rules from swallowing each other.

---

## Step 2: Implement `search()` in `handbook_search.py`
- [x] Call `embed_question(question)` to get the query vector
- [x] Call `open_collection()` to get the ChromaDB collection
- [x] Call `collection.query(query_embeddings=[question_vector], n_results=TOP_K)`
- [x] Extract `ids`, `distances`, and `metadatas` from the first result (ChromaDB returns lists of lists)
- [x] Build a list of passage dicts, iterating through the parallel lists (ids, distances, metadatas)
- [x] For each passage, calculate `score = max(0, min(1, 1 - distance))` and add all metadata fields
- [x] Sort passages by score descending (best first)
- [x] Return the sorted list

**Why this approach:** ChromaDB's `query()` returns three parallel lists: ids, distances, and metadatas. We zip them together to build our passage dicts. The score formula `1 - distance` with clamping ensures we stay in [0, 1]. Sorting by score descending puts the best match first.

---

## Step 3: Implement `found_rule_ids()` in `handbook_search.py`
- [x] Build a set of rule IDs that the search found: `found_ids = {p["rule_id"] for p in passages}`
- [x] Use `RULE_ID.findall(reply)` to extract all rule ID mentions from the reply text
- [x] Create an empty result list and a `seen` set for deduplication
- [x] Iterate through the extracted IDs in order
- [x] For each ID, if it's in `found_ids` and not in `seen`, add it to result and mark as seen
- [x] Return the result list

**Why this approach:** A set comprehension quickly builds the whitelist of valid IDs. Using `findall()` preserves the order IDs appear in the reply. The seen set ensures each ID appears only once while maintaining first-mention order.

---

## Step 4: Run tests
- [x] Run `uv run pytest tests/test_module2.py -v` and verify all tests pass (live test skipped)
- [x] Check that the test output shows 6 passed, 1 skipped

---

## Step 5: Build the index
- [x] Run `uv run build_index.py` with a real Gemini API key
- [x] Verify the output ends with "Rules indexed: 12"
- [x] Confirm the `chroma_data/` directory is created

---

## Step 6: Test end-to-end with ask.py
- [x] Run `uv run ask.py "What is my meal limit?" --as E012`
- [x] Verify the response cites FIN-001 in the citations section
- [x] Run `uv run ask.py "What does rule FIN-099 say?" --as E012`
- [x] Verify no citation for FIN-099 appears (made-up rule filtered out)

---

## Step 7: Run code quality checks
- [x] Run `uv run check.py`
- [x] Verify all checks pass (linting, type checking, etc.)

---

## Notes

**Why RAG works:** We're building a retrieval-augmented generation (RAG) system. Instead of relying on what Gemini learned during training (which could be outdated or wrong), we:
1. Convert the question to a vector (embedding) that captures its meaning
2. Find handbook passages with similar meanings using cosine similarity (vectors pointing in similar directions are related)
3. Give those specific passages to Gemini as context
4. Filter Gemini's citations to only rules we actually found

This ensures answers come from the company's current handbook, not Gemini's memory.

**Score interpretation:** A score of 1.0 means the question and passage have identical meaning (same direction in vector space). A score of 0.5 means they're somewhat related. A score near 0 means they're unrelated. The handler uses 0.7 as the threshold for "verified" confidence.

**Why we filter citations:** Gemini sometimes hallucinates rule IDs that sound plausible (like FIN-099) but don't exist. By checking citations against our search results, we guarantee every source is real and was actually used to generate the answer.
