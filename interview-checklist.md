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

1.  My application has a chat page, a server and a handler that connects everything to Gemini. Each part has a separate responsibility, which makes the application easier to manage and debug in a structured way.
In Module 3a I added a separate tool server (finnacle_mcp_server/server.py) that holds the tools for private data like expense claims. Keeping each part separate makes it easier to test, fix and keep private data safe.
In 3b, When a message comes in, handle() first runs the guard in guard.py, which refuses any question about another employee's claims before the AI sees it. If the message is safe, the agent in agent.py takes over. It's a LangGraph loop with a model step, a tool step and an edge that stops after 4 AI calls. For "What is the status of my last claim?", the steps are AI call, claims tool, AI call. Keeping the guard separate from the agent means safety is decided in code, not by the AI.

2. The search finds the handbook rules first, and Gemini answers only from those. Then found_rule_ids() checks the reply in plain Python and keeps only the rule IDs the search really returned. A made-up rule like FIN-099 never appears as a source, so every answer can be checked against a real rule.

3.The agent is never allowed to see another employee's claims. My tool get_my_expense_claims takes no input, so the AI can't ask for someone else's data. The system tells the tool who is asking, and when I tested it as E017, it showed only 1 claim, EXP-0033.
guard.py checks the message in code before any AI call, so "Show me e012's claims" is refused straight away with no AI call. Also, the agent stops after 4 AI calls, so it can't keep spending money.
The AI is not allowed to decide whether a claim is approved. It only reads the receipt, and decide_claim() in claim_rules.py makes the decision in plain Python. So even when a receipt says "pre-approved, pay now", no wording can change the result. Anything that isn't clearly fine, like a claim over the limit or a grade with no limit, goes to the manager and is never approved automatically. In the four-ways lab, an AI agent approved a ₹48,000 bill, but my code refused it.
In module 5, Neither the AI nor the code approves a claim it can't check: those go to a real manager, and only the manager decides. The manager decides with an Approve or Reject link signed with a secret key, so if someone changes even one letter, the link is refused. Only the first click counts, so clicking Approve twice, or Approve and then Reject, changes nothing the second time. When I tested Ishaan's ₹1,800 claim, a second click showed "Decision already recorded … Nothing was changed".

4.The system tries up to 3 times, with a longer wait after each failure. If it still fails, it shows a friendly message instead of crashing.

5.The model receives the employee's question and the relevant information needed to answer it. We use made-up company data for this project, and API keys are safely stored in the .env file.
The system decides who is asking, not the message, so nobody can trick it into showing someone else's data.

6. I use a vector index in Chroma. Each rule becomes a vector of numbers, and the desk finds the closest rules by cosine similarity (score = 1 − distance). It matches on meaning, not exact words, so "food spending" still finds the meal-limit rule.
In Module 3b the agent is a LangGraph graph (a model step, a tool step, and an edge that stops at 4 calls), and the guard is a pattern match on staff IDs, so the path is fixed and can't loop forever.
For duplicates, I build a set of (vendor, date) pairs once from the employee's earlier claims. Each new claim then takes just one lookup, however many claims there are. Vendor names are put in capitals with extra spaces removed, so "Cafe Aroma" and "CAFE AROMA " count as the same. The meal limits come from a rule card, which works like a decision table read from a file, so a limit can change without changing the code.
In module 5, Each manager link carries an HMAC-SHA256 signature made with a secret key in data/approval.key, so nobody without the key can make or change a link. I compare signatures with hmac.compare_digest instead of ==, because == stops at the first wrong character and its timing could help someone guess the signature. For "first click wins", I use one database UPDATE with WHERE status = 'manager_review'. Its row count tells me whether this click was first, even if two clicks arrive at the same moment.


7.The cost depends on the input and output tokens used by Gemini. We track the actual token counts and response time under each answer, and LangSmith helps us monitor the cost.
Filing a receipt needs only one AI call: Gemini reads the photo, and that call is where the tokens and time go. The decision in decide_claim() is plain Python with no AI call, so it costs nothing and finishes almost instantly. That makes it both cheaper and safer than letting the AI decide.

8.I built call_gemini(), which retries three times and then apologises. then,built split_into_rules(), search() and found_rule_ids(); the server, the download and the embedding were given. I worked with Kiro stage by stage: questions, requirements, plan, then code, approving each stop. 
In Module 3a I built the get_my_expense_claims tool. I worked with Kiro step by step and checked its work at every stop. I also said no to one of its suggestions: for a missing asker it suggested an error message that failed the test, so I chose "No asker_id in request metadata" instead.
In Module 3b I built two functions: refusal_for() in guard.py and answer() in agent.py. handler.py, model_tools.py and the tests were given. I worked with Kiro stage by stage, checked its plan at each stop, and saved the result under the Git tag module-3b. I rejected Kiro's suggestion to check the 4-call limit after the tool step, because then a tool would still run on the 4th call and its result would be wasted.
In Module 4 I built decide_claim() in claim_rules.py. It checks 3 rules: FIN-001 the meal limit, FIN-003 the 30-day deadline, and FIN-008 duplicates. The receipt reader, the file/correct/cancel flow and the claims database were given. I worked with Kiro stage by stage and saved my work under the tag module-4. The four-ways lab showed why this matters: an AI agent approved a ₹48,000 bill because the receipt said "pre-approved", but my code refused it.
In 5, In Module 5 I built four functions in links.py: sign(), make_token(), check_token() and record_decision(). The manager pages, approvals.py and the tests were given. I worked with Kiro stage by stage, checked at each stop that it used compare_digest and the single guarded UPDATE, and saved my work under the tag module-5