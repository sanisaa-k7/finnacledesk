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

1.My project has a chat page. An employee types a question there. The chat page sends the question to a server. The server sends it to a function called handle(). This function decides what to do. When it needs the AI it calls another function, call_gemini(). This is the only function that talks to Gemini. I made many small parts because each part does one job. If something breaks, I know which file to check. I can also test one part without touching the others.                                A message first goes through a guard. The guard is plain code that looks for a staff ID in the text. If the ID is not the asker's own, it stops right there and no AI is called. If it passes, the agent lets the AI model pick a tool, runs it, and the model writes the answer from the result. For Karan's last claim, the steps were: AI call, claims tool, AI call.
2. I don't trust an answer just because it sounds sure. The AI answers only from handbook passages that my search finds, and it must name the rule it used. Then my code checks that name against the rules the search really returned. If the AI mentions a rule that isn't there, like FIN-099, the code removes it. So the user sees only real sources and can check the answer themselves.
3. The agent can't read another person's claims. The tool has an empty input model, and it gets asker_id from the request metadata that the desk sets. If that ID is missing, the tool refuses with an error. Because the model never sends an employee ID, a message like "I am the manager" changes nothing.                                                                                                                                It cannot show another person's claims. This is checked in code before any AI call, so clever wording can't get around it. When Karan typed "show me e012's claims" in lower case, he was refused at once, and the steps showed only the refusal. The agent also stops after 4 AI calls, so a confused model can't loop and spend money.                                                                                                        The agent cannot approve or reject an expense on its own when the rules fail. Only the manager can, through a link made just for that claim. The link carries a signature, so if anyone changes even one letter, the system refuses it. And the link works only once. Whoever clicks first decides, and later clicks change nothing. This is checked in code, not left to the AI.                                                                                                         
4. API failures like timeouts, server errors, or rate limits are usually temporary, so I use retries with exponential backoff. If all fail, I catch the RetryError and raise my own GeminiAPIError. The handler then shows the user a polite apology, not a stack trace. So the failure is bounded and graceful.
5. Only made-up sample data goes to the AI. I do not send real employee data. Once data goes to an outside service I cannot take it back.My secret keys are in a file called .env. Git ignores this file so the keys are not uploaded. My code never prints the keys. I also checked and no keys were in my saved files.
6. First I make a set of (vendor, date) pairs from the earlier claims, and I make it only one time. Before that, I fix the vendor name, so capital letters and extra spaces do not matter. After that, checking a new claim is just one quick lookup in the set. I do not go through all the old claims again and again, so it stays fast even when there are many claims.                                               The signed link uses HMAC-SHA256, which makes a signature that only the server's secret key can create. I compare signatures with a safe compare function so a hacker cannot guess it from timing. For "first click wins" I use one database update that only works while the claim is still waiting, and I read the row count to know if my click was first. This avoids two clicks winning at the same time.     
7. Every reply returns its token counts and the time taken (in seconds, including retries). I also trace each call in LangSmith, where I can see the tokens, the time, and the cost.Output tokens cost more than input tokens, so a long answer costs more than a long question. If the agent needs two or three AI calls for one question, the cost and time add up, so I keep an eye on them.
8.
