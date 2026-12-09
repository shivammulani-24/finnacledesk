# Execution Plan: Module 2 RAG Implementation

## Files to Change

### 1. `build_index.py` (modify)
Implement the `split_into_rules(text)` function:
- Use `RULE_ID_PATTERN.finditer()` to find all rule headings in the text
- Extract rule_id and title from each match (groups 1 and 2)
- For each rule, extract text from the end of its heading to the start of the next heading (or end of text)
- Strip leading/trailing whitespace from the text
- Build the full_content field as `"{rule_id} {title}\n\n{text}"`
- Return the list of 12 rule dictionaries

### 2. `handbook_search.py` (modify)
Implement two functions:

**`search(question)`:**
- Call `embed_question(question)` to get the question vector
- Call `open_collection()` to get the Chroma collection
- Use `collection.query(query_embeddings=[embedding], n_results=TOP_K)` to find nearest passages
- Extract ids, distances, and metadatas from the query result
- Build a list of passage dicts with rule_id, title, text, source from metadata, and score = max(0, min(1, 1 - distance))
- Return the list (already in best-first order from Chroma)

**`found_rule_ids(reply, passages)`:**
- Extract the set of rule_ids from passages for fast lookup
- Use `RULE_ID.findall(reply)` to find all rule IDs mentioned in the reply
- Filter to keep only IDs that exist in the passages set
- Remove duplicates while preserving first-appearance order
- Return the filtered list

## Tests to Write

No new test files needed. The existing `tests/test_module2.py` covers all requirements:
- Splitting: `test_the_handbook_splits_into_its_12_rules`, `test_each_rule_has_its_id_title_and_text`
- Searching: `test_the_closest_rule_comes_first`, `test_passages_are_best_first_with_all_their_fields`
- Filtering: `test_only_rule_ids_the_search_found_are_kept`, `test_a_made_up_rule_is_never_shown_as_a_source`
- Live test: `test_live_the_meal_question_finds_fin_001` (skipped unless RUN_LIVE=1)

## Verification Steps

1. Run `uv run pytest tests/test_module2.py` - all tests pass (live test skipped)
2. Run `uv run build_index.py` - completes with "Rules indexed: 12"
3. Run `uv run ask.py "What is my meal limit?" --as E012` - cites FIN-001
4. Run `uv run ask.py "What does rule FIN-099 say?" --as E012` - no citations for FIN-099
5. Run `uv run check.py` - all checks pass

## What Will NOT Be Done

- No changes to `handler.py`, `main.py`, `ui/`, `gemini_client.py`, or any other files
- No modification of the download, cleaning, or embedding logic in `build_index.py`
- No changes to `open_collection()` or `embed_question()` in `handbook_search.py`
- No changes to the locked test file `tests/test_module2.py`
- No new dependencies (chromadb stays at 1.5.9)
- No changes to `.env` or key management
- No optimization or refactoring beyond the three required functions
