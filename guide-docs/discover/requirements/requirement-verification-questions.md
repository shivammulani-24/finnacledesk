# Requirements Verification Questions

## Question 1: Rule text boundaries
When extracting a rule's text from the handbook, should we include the rule heading itself in the `text` field, or only the content that comes after it?

**Options:**
A. Include the heading in the `text` field (e.g., "### FIN-001 Meals\n\nA meal for...")
B. Exclude the heading from `text`, start with the first content line (e.g., "A meal for...")
C. Include a simplified version of the heading without markdown (e.g., "FIN-001 Meals\n\nA meal for...")
D. Other (please describe)

**Recommended:** B - The heading information is already captured in `rule_id` and `title`, so `text` should contain only the rule's body content. The `full_content` field will combine them as "FIN-001 Meals\n\n{text}".

[Answer]: B


## Question 2: Whitespace handling in rule text
How should we handle whitespace and blank lines within a rule's text?

**Options:**
A. Keep all whitespace exactly as it appears in the source
B. Strip leading and trailing whitespace, but preserve internal structure
C. Normalize to single blank lines between paragraphs
D. Other (please describe)

**Recommended:** B - Trim start and end, but keep the internal structure intact so that lists and paragraphs remain readable.

[Answer]: B


## Question 3: Score calculation when distance is negative or > 1
Chroma should return cosine distances between 0 and 2, but what if something unexpected happens?

**Options:**
A. Clamp the score to [0, 1] range (score = max(0, min(1, 1 - distance)))
B. Raise an error if the distance is out of range
C. Return the raw calculation without bounds checking
D. Other (please describe)

**Recommended:** A - Clamp to [0, 1] to be defensive against any floating-point quirks or unexpected Chroma behavior. The requirement says "kept between 0 and 1".

[Answer]: A


## Question 4: Order of rule IDs in found_rule_ids()
When the reply mentions the same rule ID multiple times, should we include it once or multiple times in the result?

**Options:**
A. Include each ID only once, in order of first appearance
B. Include each ID every time it appears (allowing duplicates)
C. Include each ID only once, sorted by relevance score from passages
D. Other (please describe)

**Recommended:** A - "in the order the reply first names them" implies each ID appears once, ordered by its first mention in the reply.

[Answer]: A


## Question 5: Case sensitivity in rule ID matching
Should found_rule_ids() match rule IDs case-sensitively or case-insensitively?

**Options:**
A. Case-sensitive only (FIN-001 matches, fin-001 does not)
B. Case-insensitive (fin-001, Fin-001, FIN-001 all match)
C. Normalize to uppercase before matching
D. Other (please describe)

**Recommended:** A - The handbook and RULE_ID_PATTERN use uppercase letters. The regex pattern `[A-Z]+-\d{3}` is case-sensitive by design, so we should match exactly.

[Answer]: A


## Question 6: Handling malformed headings
If the handbook contains a heading that looks like a rule but doesn't match RULE_ID_PATTERN exactly, what should split_into_rules() do?

**Options:**
A. Skip it completely (only return rules that match the pattern)
B. Try to extract it with a more lenient pattern
C. Raise an error and stop processing
D. Other (please describe)

**Recommended:** A - The task says to use the given RULE_ID_PATTERN. If a heading doesn't match, it's not a rule for our purposes. The handbook is clean and has exactly 12 rules that match.

[Answer]: A


## Where does each rule's text end? 
Suggested answer: "From the end of its heading to the next rule heading, or to the end of the handbook."

## What about a section with no valid rule ID? 
Suggested answer: "Skip it."

## How is Chroma's distance turned into a score? 
Suggested answer: "1 minus the cosine distance, kept between 0 and 1.

## What if the reply names the same rule ID twice? 
Suggested answer: "Each ID once, in the order the reply first names it, and only IDs the search returned. Plain Python, no AI call."

## Should rule IDs match case-sensitively? 
Suggested answer: "Yes, an exact match, as the given RULE_ID pattern in handbook_search.py does."

## In what order should the passages come back? 
Suggested answer: "Best first, in the order Chroma returns them."



---

## Assumptions

Based on the existing code and tests, I'm making these assumptions:

1. **The handbook structure is stable:** Each rule starts with a heading matching `### **{RULE_ID} {Title}**` where RULE_ID matches `[A-Z]+-\d{3}`.

2. **Chroma query returns expected format:** The collection.query() returns a dict with 'ids', 'distances', 'metadatas', and 'documents' lists, all in the same order.

3. **TOP_K is respected by Chroma:** The query will return at most TOP_K results even if more passages exist.

4. **Empty results are possible:** If the index is empty or corrupted, search() should return an empty list rather than failing.

5. **The reply can mention rules not in passages:** Gemini might hallucinate rule IDs (like FIN-099). Our job is to filter them out.

6. **Score interpretation:** A score closer to 1 means better match (cosine similarity), so we use `1 - distance`.
