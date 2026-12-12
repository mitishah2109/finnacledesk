# Requirements: Module 2 - RAG over the handbook

## Goal
Enable FinnacleDesk to answer Finance questions from the company handbook instead of Gemini's general knowledge. The desk must show only verified sources so the Finance team can audit every answer.

## Functional Requirements

### FR1: Split handbook into searchable passages
The handbook text must be split into 12 individual rule passages, one per rule heading. Each passage contains:
- `rule_id`: the rule identifier (e.g., "FIN-001")
- `title`: the rule title (e.g., "Meals")  
- `text`: the rule's content from the end of its heading to the start of the next heading (level-3 `###` heading). A rule's text stops at the next heading, so no rule swallows the next one.
- `full_content`: formatted as `"{rule_id} {title}\n\n{text}"` for embedding

**How tested:** The test `test_the_handbook_splits_into_its_12_rules()` checks that 12 rules are extracted with valid IDs. The test `test_each_rule_has_its_id_title_and_text()` verifies FIN-001 contains "2,500" (from its own text) but not "FIN-003" (which would mean it swallowed the next rule).

### FR2: Search by semantic similarity
Given a question, return the TOP_K (5) most relevant passages using:
- Gemini's embedding model to convert the question to a vector
- ChromaDB's cosine similarity to find closest passages
- A similarity score from 0 (unrelated) to 1 (identical meaning) for each passage

The score is 1 minus the cosine distance that ChromaDB returns, clamped to [0, 1].

**How tested:** The test `test_the_closest_rule_comes_first()` with fake embeddings checks that FIN-003 ranks first when the question vector is closest to it. The test `test_passages_are_best_first_with_all_their_fields()` verifies passages are sorted by descending score, all scores are in [0, 1], and each passage has the required fields.

### FR3: Filter citations to verified rule IDs
Only rule IDs that the search actually found are kept. If Gemini's reply mentions FIN-099 but the search only found FIN-001 and FIN-003, the citations list excludes FIN-099. An ID the search didn't find is never returned. Rule IDs are returned in the order the reply first mentions them, with no duplicates.

**How tested:** The test `test_only_rule_ids_the_search_found_are_kept()` checks that FIN-099 is filtered out when not in passages. The test `test_a_made_up_rule_is_never_shown_as_a_source()` runs the full handler flow to confirm made-up rules don't appear in the response's citations.

### FR4: Clear error for missing index
If the handbook index doesn't exist (the user hasn't run `build_index.py` yet), `open_collection()` raises a `FileNotFoundError` with the message "The handbook index is missing. Please run: uv run build_index.py". The `search()` function does not catch or hide this error—it propagates to the caller so the user sees the clear instruction.

**How tested:** Manual verification by deleting the `chroma_data/` directory and running `uv run ask.py`. The error message guides the user to build the index. The given `open_collection()` already implements this check.

## Guardrails

### G1: No hallucinated sources
**What must never happen:** A rule ID that the semantic search did not find must never appear in the desk's citations, even if Gemini mentions it in the reply text.

**How code enforces it:** The `found_rule_ids()` function uses a whitelist approach. It extracts all rule IDs from the reply using regex, then keeps only those that match a `rule_id` in the passages list. Made-up IDs are filtered out before the handler builds the citations response.

### G2: Preserve rule boundaries  
**What must never happen:** One rule's text must not include the next rule's content, which would cause incorrect search results and wrong citations.

**How code enforces it:** The `split_into_rules()` function uses `RULE_ID_PATTERN` to find all rule heading positions, then slices the text from the end of one heading to the start of the next heading. A rule's text stops at the next heading, so each rule gets only its own section. The test verifies FIN-001's text does not contain "FIN-003".

### G3: Score validity
**What must never happen:** Search scores outside [0, 1] would break the handler's confidence logic (verified >= 0.7, partial < 0.7).

**How code enforces it:** The `search()` function clamps the calculated score using `max(0, min(1, 1 - distance))` to handle any floating-point edge cases from ChromaDB, ensuring all scores stay within the valid range.

## Test Strategy

**Unit tests** (`tests/test_module2.py`):
- Use the saved handbook copy (no download needed)
- Use a fake embedder with predictable vectors (no API key needed)
- Use an ephemeral ChromaDB collection (no persistent index needed)
- Test each function in isolation

**Integration test** (`uv run build_index.py`):
- Downloads handbook, cleans it, splits into 12 rules, embeds with real Gemini API, stores in ChromaDB
- Success: ends with "Rules indexed: 12"

**End-to-end tests** (`uv run ask.py`):
- Test 1: `"What is my meal limit?" --as E012` should cite FIN-001
- Test 2: `"What does rule FIN-099 say?" --as E012` should show no citation for FIN-099 (guardrail G1)

**Code quality** (`uv run check.py`):
- Linting and type checking pass
