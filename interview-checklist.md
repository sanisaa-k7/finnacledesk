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
| 2 | The rule-ID check | A set of the IDs the earch returned | Membership is checked in one step, however many rules there are |
| 3b | The agent | A graph: a model step, a tool step, and an edge that checks the limits | The path is fixed and testable; it can't loop forever |
| 3b | The guard | A pattern match on staff IDs, before any AI call | No wording can reach the model with someone else's ID |
| 4 | The rule card | A decision table, read from a file | A limit changes without a code change |
| 4 | The duplicate check | A set of (vendor, date) pairs from the employee's earlier claims | Each duplicate check is one lookup, however many claims there are |
| 5 | The claim's life | A state machine: waiting, then approved or rejected | No claim can skip a step or go back |
| 5 | Exactly once | One conditional update, with a signature (a hash) on the link | The first click wins; a changed link is refused |

## Your notes

For each question, write two or three sentences in your own words, with one real number or file name from your build.

1.The system has a chat page. An employee types a question and the page sends it to a server. The server passes it to a function named handle() which decides the next action. Only one function call_gemini() communicates with Gemini. The code is divided into small modules with a single responsibility each so a fault can be traced to one file and a single module can be tested in isolation.
Every message first passes through a guard. The guard is plain code that looks for a staff ID in the text. If the ID does not belong to the asker, processing stops and no AI call is made. Otherwise the model selects a tool the tool runs and the model composes the answer from its result. For Karan's last claim the steps were: AI call, claims tool, AI call.
2. I don't trust an answer just because it sounds sure. The AI answers only from handbook passages that my search finds, and it must name the rule it used. Then my code checks that name against the rules the search really returned. If the AI mentions a rule that isn't there, like FIN-099, the code removes it. So the user sees only real sources and can check the answer themselves.
3. The agent cannot read another employees claims. The tool accepts no employee ID from the model it reads asker_id from request data set by the desk and refuses if it is missing. A message such as I am the manager therefore has no effect. When Karan typed show me e012s claims in lower case the request was refused immediately. The agent also cannot approve or reject a claim that fails a rule. Only the manager can do so through a link issued for that one claim. When the last character of that link was altered, the system returned Link refused and a second click changed nothing. In addition, the agent stops after four AI calls which prevents runaway loops and cost.                                                                                                         
4. API failures like timeouts, server errors, or rate limits are usually temporary, so I use retries with exponential backoff. If all fail, I catch the RetryError and raise my own GeminiAPIError. The handler then shows the user a polite apology, not a stack trace. So the failure is bounded and graceful.
5. Only made-up sample data goes to the AI. I do not send real employee data. Once data goes to an outside service I cannot take it back.My secret keys are in a file called .env. Git ignores this file so the keys are not uploaded. My code never prints the keys. I also checked and no keys were in my saved files.
6. The code builds a set of (vendor, date) pairs from the earlier claims once. Vendor names are normalised first so differences in capitalisation or spacing do not matter. Checking a new claim is then a single lookup rather than a scan of all earlier claims so it remains fast as claims grow. The manager link is signed with HMAC-SHA256, so a valid link cannot be created without the secret key. For first click wins one database update runs only while the claim is waiting and the number of rows changed shows whether the click was the first. On claim EXP-0040 a second click changed nothing.     
7. Every reply returns its token counts and the time taken (in seconds, including retries). I also trace each call in LangSmith, where I can see the tokens, the time, and the cost.Output tokens cost more than input tokens, so a long answer costs more than a long question. If the agent needs two or three AI calls for one question, the cost and time add up, so I keep an eye on them.
8. I built FinnacleDesk, a finance help desk for employees. It answers policy questions from a handbook, reads expense receipts, applies the expense rules in code, and sends rule failures to a manager through a signed, single-use link. Automated evals run on every push to GitHub.
I worked in small stages with an AI coding assistant (Kiro). For each stage it first asked questions, then wrote requirements, an execution plan and a code plan, and only then wrote code. I read each document, answered its questions, and checked the plans before approving them. I did not rely on the assistant's own report. I ran the tests myself, tried the desk by hand (for example, a changed link and a second click on a manager link), and saved each stage in Git with a tag. When the assistant added unwanted scratch files, I removed them before committing. I also made a rule fail on purpose to confirm that GitHub turned red and then green again.
