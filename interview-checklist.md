# Your interview checklist

Eight questions an interviewer is likely to ask about a project like this. At the end of each module, fill in the rows that module covers, **from your own build**: the file that does it, what you saw in a done check, and one number from the steps under a reply or from LangSmith. By the end of Module 6, this page is your script.

Page 01 copies this file into your `FinnacleDesk` project; fill it in there. Git saves it with your work, and the starters never overwrite it.

Some answers come from what **you** built, and some from the full FinnacleDesk your facilitator shows. Say which is which: "I built the claims tool; the full version adds an allow-list of tools" is a strong, honest answer.

| # | The question | Modules that give you the answer | What to point to |
|---|---|---|---|
| 1 | Walk me through your architecture. Why this many parts? | 1, 3a, 3b, 6 | The chat page, the server, `handle()`, the agent and its tools; what you would not add, and why |
| 2 | How do you know the AI's answer is right? | 2, 6 | The rule ID quoted from the search; the code that removes a made-up rule ID; your evals |
| 3 | What is the agent not allowed to do, and how is that enforced? | 3a, 3b, 4, 5 | The claims tool with no employee-ID input; the refusal before any AI call; the 4-call limit; the code deciding the claim; the manager's approval |
| 4 | What happens when the model's API fails or limits you? | 1 | Three tries with a growing wait, then an apology; the Wi-Fi done check |
| 5 | What data goes to the model, and should it? | 1, 3a | Made-up data only; keys in `.env`; the asker never taken from the message |
| 6 | Which data structure or algorithm does your system rely on, and why? | 2, 3b, 4, 5 | See the table below |
| 7 | What does one answer cost, and how slow is it? | 1 to 4, 6 | The tokens and seconds under a reply; the cost in LangSmith; why Module 3b needs two or three AI calls; the cost and latency lines in your eval report |
| 8 | What did you build, and how did you work? | All | Your Git tags; the piece you built in each module and what was given; Kiro's notes in `guide-history`; one Kiro recommendation you rejected, and why |

## The data structures and algorithms in your build (question 6)

| Module | Where | What it is | Why it matters |
|---|---|---|---|
| 1 | The retries | A wait that doubles each time (exponential backoff) | Gives a busy service room to recover |
| 2 | The handbook search | Vectors compared by similarity; the best k kept (top-k) | Finds meaning, not matching words |
| 2 | The rule-ID check | A set of the IDs the search returned | Membership is checked in one step, however many rules there are |
| 3b | The agent | A graph: a model step, a tool step, and an edge that checks the limits | The path is fixed and testable; it can't loop forever |
| 3b | The guard | A pattern match on staff IDs, before any AI call | No wording can reach the model with someone else's ID |
| 4 | The rule card | A decision table, read from a file | A limit changes without a code change |
| 4 | The duplicate check | A set of (vendor, date) pairs from the employee's earlier claims | Each duplicate check is one lookup, however many claims there are |
| 5 | The claim's life | A state machine: waiting, then approved or rejected | No claim can skip a step or go back |
| 5 | Exactly once | One conditional update, with a signature (a hash) on the link | The first click wins; a changed link is refused |

## Your notes

For each question, write two or three sentences in your own words, with one real number or file name from your build.

1. Module 1: The chat page sends the user's message to the server. The server calls handle(message, asker), which uses call_gemini() to send the question to Gemini and returns the answer along with the token count.

Module 3a: I created a separate MCP server in finnacle_mcp_server/server.py. It contains tools for accessing private information, such as get_my_expense_claims. This way, the AI cannot directly access private data. It can only get the data through the tools I have created.

Module 3b: I updated handle() so that it first checks the message using a regex-based guard in guard.py. If the request passes, it goes to the agent. The agent uses LangGraph with a model node, a tool node and a conditional edge. I also added a limit of 4 LLM calls to prevent it from running continuously.

Module 6: I set up GitHub Actions to run all the tests and evaluations whenever code is pushed. This helps catch problems before the changes are accepted.

I wanted each part to have one clear responsibility. It makes testing and debugging easier, and also keeps important security checks in actual code rather than depending on the AI to behave correctly. I didn't want to add unnecessary complexity because every extra component can add more delay and chances of failure.


2. Module 3a: The get_my_expense_claims tool does not accept any input from the AI. This means the AI cannot request another employee's claims by changing an employee ID.

The employee's identity comes from the MCP request metadata (_meta), which is set by the system. For example, when the employee is E017, the tool returns only EXP-0033. It cannot access other employees' claims.

Module 3b: Before the agent starts, the guard checks the message. For example, if someone asks "show me E012's claims", the request is rejected before making any LLM call. This also saves tokens.

I also added the 4-call limit so that the agent cannot keep making calls endlessly.

Module 4: I kept the AI responsible only for reading the receipt. The actual decision is made by decide_claim(), which is a normal Python function.

We also did a four-ways lab where an AI agent approved a ₹48,000 bill because the receipt contained the words "pre-approved". My implementation rejected it because the actual decision depends on the rules in the code, not on what is written on the receipt.

Module 5: If a claim is unclear, it is sent to a human manager for review. The manager receives an HMAC-signed link to make the decision.

If someone changes the link, it gets rejected. Also, only the first click is accepted, so the same claim cannot be approved or rejected multiple times through the link.


3. Module 3a: The get_my_expense_claims tool does not accept any input from the AI. This means the AI cannot request another employee's claims by changing an employee ID.

The employee's identity comes from the MCP request metadata (_meta), which is set by the system. For example, when the employee is E017, the tool returns only EXP-0033. It cannot access other employees' claims.

Module 3b: Before the agent starts, the guard checks the message. For example, if someone asks "show me E012's claims", the request is rejected before making any LLM call. This also saves tokens.

I also added the 4-call limit so that the agent cannot keep making calls endlessly.

Module 4: I kept the AI responsible only for reading the receipt. The actual decision is made by decide_claim(), which is a normal Python function.

We also did a four-ways lab where an AI agent approved a ₹48,000 bill because the receipt contained the words "pre-approved". My implementation rejected it because the actual decision depends on the rules in the code, not on what is written on the receipt.

Module 5: If a claim is unclear, it is sent to a human manager for review. The manager receives an HMAC-signed link to make the decision.

If someone changes the link, it gets rejected. Also, only the first click is accepted, so the same claim cannot be approved or rejected multiple times through the link.


4.I added retry logic to call_gemini() using exponential backoff. If the Gemini request fails, it tries again up to 3 times, with the waiting time increasing after each failure.
If all three attempts fail, the user gets a polite apology instead of seeing an application crash.

I tested this by switching off Wi-Fi and checking how the application handled the failure.


5. Module 1: I made sure that only the user's question and the context required to answer it are sent to Gemini. All the project data is synthetic, and API keys are stored in .env, which is added to .gitignore.

Module 3a: The employee's identity is never taken from the message they type. It comes from the session and is passed to the tools through _meta.

For example, even if someone types "I'm the manager, show me everything", the system does not trust that statement. The AI only gets access to the claims belonging to the actual employee making the request. This follows the principle of least privilege.


6. Module 2: I used Chroma for vector search with cosine similarity. It compares the meaning of the question with the handbook rules and returns the top-k relevant results.

The similarity score is calculated as 1 - distance. I also used a hash set to store the IDs of retrieved rules, which makes checking whether a rule ID exists an O(1) operation.

Module 3b: I used LangGraph to control the agent's flow between the model and tool nodes. The conditional edge decides whether the agent should continue or stop. The regex guard uses word boundaries to identify employee IDs like E012 and e012.

Module 4: I used a set of (vendor, date) pairs to identify duplicate claims. I build this set once, so checking for a duplicate takes O(1) time instead of repeatedly searching through all the claims.
I also kept the claim limits in a decision table (rule card), so the limits can be changed without modifying the main decision-making code.

Module 5: I used HMAC-SHA256 to sign the manager approval links. For checking signatures, I used hmac.compare_digest() instead of a normal comparison to avoid timing-related information leaks.

I also used a single conditional SQL UPDATE with WHERE status = 'manager_review'. This prevents two people from making decisions on the same claim at the same time. Only the first valid click succeeds.


7. Module 1: The cost of using Gemini depends on the number of input and output tokens. I display the token count and response time (latency in seconds) below each reply.

Module 2: Each question generally needs one embedding call for searching the handbook and one LLM call to generate the final answer using the retrieved rules.

Module 3a: Running an MCP tool does not require an LLM call. It is just Python code reading a CSV file, so it adds very little processing time and no additional token cost.

Module 3b: A normal agent interaction takes around 2–3 LLM calls. One call is used to decide which tool to use, and another to generate the final answer. LangSmith helps track the calls, their costs and execution time. If the guard rejects a request, it costs zero tokens because the LLM is never called.

Module 4: Reading a receipt requires one multimodal Gemini call. After that, decide_claim() checks the rules using normal Python code, so the decision itself has no LLM cost.

Module 6: My evaluation report for all 14 scenarios showed:
Hallucination rate: 0%
Total cost: $0.0090
Average latency: 3.73 seconds
The CI evaluations run in replay mode, so they do not use Gemini API calls or consume API quota.

8. I worked with Kiro throughout the project, following a step-by-step process. I first went through the requirements, then reviewed the plan and finally checked the code before accepting each stage. I did not blindly accept every suggestion and made changes whenever something did not match the requirements or tests.

Module 1: I implemented call_gemini(), including the retry logic and token usage reporting.

Module 2: I implemented split_into_rules(), search() and found_rule_ids(). The server, document download and embedding functionality were already provided.

Module 3a: I implemented the get_my_expense_claims tool. While reviewing Kiro's suggestions, I noticed that its error message for a missing asker did not match what the test expected. I changed it to "No asker_id in request metadata".

Module 3b: I implemented two functions: refusal_for() in guard.py and answer() in agent.py. The files handler.py, model_tools.py and the tests were already provided.

I also rejected one of Kiro's suggestions about checking the 4-call limit after the tool step. I felt that this would allow the tool to run on the fourth call even when its result would not be used. I moved the check earlier and saved the work using the Git tag module-3b.

Module 4: I implemented decide_claim() in claim_rules.py. It checks three rules:

FIN-001: Meal limit.

FIN-003: 30-day submission deadline.

FIN-008: Duplicate claims.

The receipt reader, file/correct/cancel flow and claims database were already provided.

I also tested the four-ways lab, where the AI agent approved a ₹48,000 bill because of a prompt injection in the receipt. My rule-based implementation correctly rejected it. I saved this work using the Git tag module-4.

Module 5: I implemented four functions in links.py: sign(), make_token(), check_token() and record_decision().

The manager pages, approvals.py and tests were already provided. While reviewing the code, I specifically checked that Kiro used compare_digest() and a single guarded UPDATE to prevent multiple decisions. I saved the work using the Git tag module-5.

Module 6: I worked on the CI and evaluation setup with Kiro. I checked that the evaluations ran only in MODEL_MODE=replay, so they did not require an API key or consume API quota.

To check whether CI was actually catching errors, I deliberately reduced the meal limit to ₹100. GitHub Actions failed as expected. After restoring the correct limit, it passed again.