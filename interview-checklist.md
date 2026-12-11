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

1.The chat page sends every message to the server, which passes it to one function: handle(message, asker). The asker comes from the session, not from what the user types.
Inside handle(), a guard runs first. It's a regex check that blocks any question about another employee's data before any LLM call. If the message is safe, it goes to the agent, a LangGraph StateGraph with a model node, a tool node, and a conditional edge that stops after 4 LLM calls. The tools live on a separate MCP server, so private data can only be reached through tools I control.
I kept the parts separate so each one does one job, is easy to test, and keeps the safety rules in code, not in the AI. I wouldn't add more parts unless there was a real need, because every extra part adds cost, delay and more things that can break.

2. The search finds the handbook rules first, and Gemini answers only from those. Then found_rule_ids() checks the reply in plain Python and keeps only the rule IDs the search really returned. A made-up rule like FIN-099 never appears as a source, so every answer can be checked against a real rule.

3. Safety rules go in code not prompts since prompts can be tricked.
The agent cannot access other's data. get_my_expense_claims takes no inputs. The asker ID is passed through the MCP request's _meta by the system, so the AI can't ask for anyone else. As E017, it returns only EXP-0033.
The guard blocks requests like 'show me e012's claims' before any LLM call, so it costs zero tokens.
The agent stops after 4 LLM calls. The model node counts them and the conditional edge stops the loop.
The agent does not decide the money. the AI only reads the receipt, and decide_claim(), a pure function, makes the decision. In the four-ways lab, an AI agent approved a ₹48,000 bill because the receipt said 'pre-approved' (a prompt injection), but my code refused it.
When anything unclear goes to a manager, or the amount exceeds the grade limit,wor there is no rule mentioned then it goes to the manager. 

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