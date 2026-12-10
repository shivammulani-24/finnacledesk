# Code Generation Plan: Module 2 RAG Implementation

## Step 1: Implement split_into_rules() in build_index.py
- [x] Read the current build_index.py to understand context around the function
- [x] Use `RULE_ID_PATTERN.finditer(text)` to find all rule heading matches
- [x] Convert matches to a list to access them by index
- [x] Loop through matches, extracting rule_id (group 1) and title (group 2)
- [x] For each rule, calculate text boundaries: from end of current match to start of next match (or end of text)
- [x] Extract and strip the text between boundaries
- [x] Build full_content as f"{rule_id} {title}\n\n{text}"
- [x] Construct dict with rule_id, title, text, full_content
- [x] Return the list of rule dictionaries

## Step 2: Implement search() in handbook_search.py
- [x] Read the current handbook_search.py to understand the given helpers
- [x] Call embed_question(question) to get the query embedding vector
- [x] Call open_collection() to get the Chroma collection
- [x] Execute collection.query(query_embeddings=[embedding], n_results=TOP_K)
- [x] Extract result['ids'][0], result['distances'][0], result['metadatas'][0] (Chroma wraps in nested lists)
- [x] Zip the three lists together to process each passage
- [x] For each passage, calculate score = max(0, min(1, 1 - distance))
- [x] Build passage dict with rule_id, title, text, source from metadata, plus score
- [x] Return the list of passage dicts (already in best-first order)

## Step 3: Implement found_rule_ids() in handbook_search.py
- [x] Extract the set of rule_ids from passages list for O(1) lookup
- [x] Use RULE_ID.findall(reply) to find all rule ID strings in the reply
- [x] Create an empty result list to preserve order
- [x] Loop through found IDs, checking if each is in the passages set
- [x] Skip IDs already in the result list (avoid duplicates)
- [x] Append valid IDs to result list
- [x] Return the filtered, deduplicated list in first-mention order

## Step 4: Run all tests
- [x] Execute `uv run pytest tests/test_module2.py` and verify all non-live tests pass
- [x] Check output for any warnings or failures
- [x] Verify the test summary shows expected passed/skipped counts

## Step 5: Build the index
- [x] Execute `uv run build_index.py`
- [x] Verify output ends with "Rules indexed: 12"
- [x] Check that chroma_data/ directory is created

## Step 6: Test with ask.py (meal question)
- [x] Execute `uv run ask.py "What is my meal limit?" --as E012`
- [x] Verify FIN-001 appears in the citations
- [x] Verify no hallucinated rule IDs appear

## Step 7: Test with ask.py (FIN-099 question)
- [x] Execute `uv run ask.py "What does rule FIN-099 say?" --as E012`
- [x] Verify no citations appear for FIN-099 (since it doesn't exist)
- [x] Verify the response indicates the rule isn't found

## Step 8: Run code quality checks
- [x] Execute `uv run check.py`
- [x] Verify all lines show PASS
- [x] Fix any style or type issues if they appear

## Step 9: Final verification
- [x] Review all three functions for correctness
- [x] Confirm no changes were made to given code
- [x] Verify all success criteria are met
