# Module 2 Requirements: RAG over the Finance Handbook

## Goal

Enable FinnacleDesk to answer Finance policy questions by retrieving relevant handbook rules and citing only the rules the search actually found, preventing hallucinated rule IDs from appearing as sources.

## Functional Requirements

### FR1: Split handbook into rule passages
The `split_into_rules(text)` function in `build_index.py` must parse the cleaned handbook text and return a list of 12 rule dictionaries, one per rule, in handbook order. Each dict contains:
- `rule_id`: the rule ID extracted from the heading (e.g., "FIN-001")
- `title`: the rule title extracted from the heading (e.g., "Meals")
- `text`: the rule's body content, from the end of its heading to the start of the next heading (or end of handbook), with leading and trailing whitespace stripped
- `full_content`: formatted as `"{rule_id} {title}\n\n{text}"` for embedding

The function uses the given `RULE_ID_PATTERN` regex: `### \*\*([A-Z]+-\d{3}) (.+?)\*\*`. Headings that don't match are skipped.

**Test:** `uv run pytest tests/test_module2.py::test_the_handbook_splits_into_its_12_rules` and `test_each_rule_has_its_id_title_and_text` pass.

### FR2: Search for closest passages by meaning
The `search(question)` function in `handbook_search.py` must find the TOP_K (5) handbook passages most relevant to the question, using semantic search with embeddings. Each passage in the returned list is a dict with:
- `rule_id`, `title`, `text`, `source` (from the passage's Chroma metadata)
- `score`: relevance from 0 (unrelated) to 1 (very close), calculated as `1 - distance` where distance is Chroma's cosine distance, clamped to [0, 1]

Passages are returned best-first in the order Chroma provides them.

The function uses the given `embed_question()` to convert the question to a vector, and `open_collection()` to access the index.

**Test:** `uv run pytest tests/test_module2.py::test_the_closest_rule_comes_first` and `test_passages_are_best_first_with_all_their_fields` pass.

### FR3: Filter cited rule IDs to only found rules
The `found_rule_ids(reply, passages)` function in `handbook_search.py` must return a list of rule IDs that:
1. Appear in the Gemini reply text (matching pattern `[A-Z]+-\d{3}`, case-sensitive)
2. Were actually found by the search (exist in the `passages` list)
3. Are ordered by their first appearance in the reply
4. Contain each ID only once (no duplicates)

This is plain Python with regex matching—no AI call. Rule IDs Gemini invents (e.g., FIN-099) that weren't in the search results are filtered out.

**Test:** `uv run pytest tests/test_module2.py::test_only_rule_ids_the_search_found_are_kept` and `test_a_made_up_rule_is_never_shown_as_a_source` pass.

## Guardrails

### G1: No hallucinated sources
A rule ID must never appear in the citations unless the search found it. The `found_rule_ids()` function acts as a filter: even if Gemini names FIN-099 (which doesn't exist), it won't be shown as a source. This is enforced by checking each ID against the `passages` list before including it.

### G2: Preserve given code
The download, cleaning, embedding and Chroma storage in `build_index.py`; the `open_collection()` and `embed_question()` helpers in `handbook_search.py`; and all of `handler.py`, `main.py`, `ui/` and the locked test file remain unchanged. Only the three specified functions are implemented.

### G3: Accurate rule boundaries
Each rule's text must stop at the next rule's heading, not include it. This prevents one rule from swallowing the next and ensures each passage contains only its own content. The regex is applied to find all headings, then text is extracted between consecutive matches.

## How Each Requirement Will Be Tested

**FR1 (split_into_rules):**
- Unit tests check that the handbook produces exactly 12 rules
- Each rule has all four required fields
- FIN-001's text contains "2,500" (from its own content) but not "FIN-003" (the next rule)
- Run `uv run build_index.py` and verify it ends with "Rules indexed: 12"

**FR2 (search):**
- Unit test with fake embeddings checks the closest passage comes first
- Scores are between 0 and 1, passages are sorted best-first
- Each passage has all required fields
- Live test with real index verifies FIN-001 appears in top 3 results for "What is my meal limit?"

**FR3 (found_rule_ids):**
- Unit test with mock passages checks that FIN-099 (not in passages) is filtered out while FIN-001 (in passages) is kept
- Integration test through handler checks that a reply citing both a real rule and FIN-099 shows only the real rule in citations
- Order test verifies IDs appear in the order the reply first mentions them

**Integration:**
- Run `uv run ask.py "What is my meal limit?" --as E012` and verify FIN-001 is cited
- Run `uv run ask.py "What does rule FIN-099 say?" --as E012` and verify no citations appear for FIN-099
- Run `uv run check.py` to verify code style and type hints
