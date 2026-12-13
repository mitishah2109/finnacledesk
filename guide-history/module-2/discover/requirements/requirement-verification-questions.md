# Requirement Verification Questions: Module 2

## Question 1: Rule text boundaries
When splitting the handbook, should a rule's text include:
- A: Only the paragraph(s) under its heading, stopping at the next heading (even a subheading like "AUTO-001 conditions")
- B: Everything under its heading including any subheadings and their content
- C: Only the paragraph(s) under its heading, but include "AUTO-001 conditions" as part of AUTO-001's text
- D: Other (please describe)

**Recommended:** C
**Reason:** The handbook shows "AUTO-001 conditions" as a subheading within AUTO-001's section. It makes sense for that detail to be part of AUTO-001's searchable text so questions about AUTO-001 conditions find the right rule.

[Answer]:C

---

## Question 2: Search score threshold
Should there be a minimum score threshold below which passages are excluded from results?
- A: No threshold - return TOP_K passages regardless of score
- B: Yes, exclude passages with score < 0.5
- C: Yes, exclude passages with score < 0.3
- D: Other (please describe)

**Recommended:** A
**Reason:** The handler already has confidence levels (verified >= 0.7, partial < 0.7) and can tell the user when no good match exists. The search should just return the best available matches.

[Answer]:A

---

## Question 3: Rule ID extraction order
When `found_rule_ids()` returns rule IDs in "the order the reply first names them", if a reply mentions "FIN-001 and FIN-003, see also FIN-001 again", should the result be:
- A: ["FIN-001", "FIN-003"] - each ID appears once, in order of first mention
- B: ["FIN-001", "FIN-003", "FIN-001"] - all mentions preserved
- C: ["FIN-001", "FIN-001", "FIN-003"] - sorted by frequency then first mention
- D: Other (please describe)

**Recommended:** A
**Reason:** "Order the reply first names them" means the order of first appearance. Duplicates don't add information for citation purposes.

[Answer]:A

---

## Question 4: Score calculation edge cases
The score is "1 minus the cosine distance, kept between 0 and 1". If Chroma returns a negative distance (which shouldn't happen with cosine but could due to floating point), should we:
- A: Clamp the score to [0, 1] using max(0, min(1, 1 - distance))
- B: Raise an error
- C: Return the score as-is and let it be negative
- D: Other (please describe)

**Recommended:** A
**Reason:** The requirement says "kept between 0 and 1". Clamping handles any unexpected edge cases gracefully.

[Answer]:A

---

## Question 5: Empty search results
If `open_collection()` returns an empty collection or the query returns no results (which shouldn't happen in normal use), should `search()`:
- A: Return an empty list []
- B: Raise an exception
- C: Return a list with a placeholder passage
- D: Other (please describe)

**Recommended:** A
**Reason:** The handler already checks if passages is empty and handles it gracefully. Returning [] is the simplest contract.

[Answer]:A

---

## Question 6: Case sensitivity in rule ID matching
When extracting rule IDs from the reply, should `found_rule_ids()` match:
- A: Case-sensitive only (FIN-001 matches, fin-001 does not)
- B: Case-insensitive (FIN-001, fin-001, Fin-001 all match)
- C: Normalize the reply to uppercase before matching
- D: Other (please describe)

**Recommended:** A
**Reason:** The handbook and the given RULE_ID pattern both use uppercase letters only. Gemini should follow that format. Matching case-sensitive keeps the extraction precise.

[Answer]:A

---

## Assumptions

1. **Handbook structure is stable:** The handbook format with `### **RULE-ID Title**` headings won't change during this module.

2. **ChromaDB returns valid distances:** The collection's cosine distance metric returns values that make sense for the formula `score = 1 - distance`.

3. **One rule per ID:** Each rule ID appears exactly once as a heading in the handbook.

4. **Gemini cites correctly:** When Gemini cites rules, it uses the exact format "FIN-001" (uppercase letters, hyphen, three digits).

5. **TOP_K is reasonable:** The constant `TOP_K = 5` in `handbook_search.py` is appropriate for the size of the handbook (12 rules).

6. **Test embeddings are valid:** The fake embedder in tests returns valid vectors that Chroma's cosine similarity can handle.
