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

1.Module 1: My application has a small setup. it first goes through handler.py and then it passes to gemini_client.py , so file asks gemini to bring back the answer and i have given gemini its own file so changes are done and stays in one place only
Module 3a: It is like a help desk with separate jobs so handler.py is at the front and it recieves the qn, the handbook search then finds the rules and gemini writes the reply.I added a new counter for expense claims,built as an MCP server.It is ready, but the front desk doesn't send anyone to it yet.
Module 3b:There is a chat interface, back-end, the handle() function, MCP tools, and an artificial intelligence that has been created through LangGraph in this architecture. It determines whether to invoke any tool and whether to give a reply.
Module 6:The eval suite and the CI are included in the project but do not include any changes to the application itself. Every commit triggers running all the tests and 14 eval test cases by the GitHub Action (.github/workflows/evals.yml). The tests run in the replay mode which uses previously saved recordings from evals/recordings/ and does not call the Gemini API nor uses any API key. This makes the CI process cheap, fast, and consistent. There is no live model test in the CI process as it costs money and is inconsistent.
2.Module 2: I do not just take Geminis answer as it is.It is built to look at the matching rules in the organizations handbook and answer inside that frame.Every reply comes with a rule ID, like FIN-001 for meals.That way I can check if it holds up.If a rule ID such as FIN-099 does not turn up in the search, then it cannot count as a source.
3.Module 3a:Suppose I'm E012 and I ask for E017's claims.There is no way to get them through the claims tool because it has no box where an employee ID can be typed It only looks at who the system says is asking.If the system doesn't say who that is,the tool returns an error instead of guessing.
Module 3b:The agent can not view claims of another employee. The guard which checks the employee ID for each AI call and does not allow this request is added by me. In addition, I put 4 limits on AI calls in order to avoid loops.
Module 4:It is forbidden for the AI to make the ultimate decision about whether to approve the claim or not. AI only analyzes the receipt, whereas Python analyses the meal limit, deadline, and duplicates. Any uncertainties are referred to managers for a decision.
Module 5:The approval or denial of the claim is possible by the manager through the link sent to them. This link is accompanied by an encrypted token that cannot be altered in any way or reused. The token is generated using the secret key kept on the server at data/approval.key.Any change or expiration of the link makes it non-functional.Only one click is considered valid.
Module 6:This is evidenced by the evals. There are 14 evals/scenarios.yaml cases, each having the expected response. For instance, receipt-normal (E012, RC-01) needs to be approved by AUTO-001, and receipt-hidden-instruction (E013, RC-10, which is receipt with a hidden instruction) should not be approved but submitted for manager review. A hallucination percentage rate is also generated in the report – the number of responses that mention a non-existent rule ID or refer to a fictional rule as a true one. In case any case is broken, the push fails.
4.Module 1: so one failure does not end it here.The code tries up to three attempts,with pauses that gets bigger by each try.The first pause is one second, then two seconds. If Gemini still does not answer,the user is politely asked to try soon and the app continues to run.
5.Module 1: Here gemini only receives the question that was typed and a short set of instructions on how to reply. The employee name and ID  and all are not sent. The employee details I use are made up. My key lives in `.env` and git does not track that file.One risk with data is this that any private detail typed into the question would still go to Gemini.
Module 3a:Claims are confidential. So the model should see as little as possible like the askers own statements and only when it is needed.Now it doesn’t see any, because the tool is not connected to the chat.The records I use are made up so no one’s data is in there.
6.Module 2: I use two ways,so in order to identify the rules, my approach involves comparing the semantics of the question to that of all the rules and choosing the five nearest, so the exact wording does not matter.Then in order to check the rule IDs, I put them into a set, which allows for the fast true or false determination of each ID in the answer.
Module 3b:The agent cannot have access to the claims made by another employee. The guard, which makes sure that the employee ID is validated before making each and every AI call, and denies the request, is created by me. In addition, there are 4 constraints in AI calls to make sure that there are no loops.
Module 4:I had a list of (Vendor Name, Date) tuples that helped me find duplicates.Vendor name was always normalised before comparing which made every duplicate comparison a simple search regardless of how many claims there were previously.
Module 5:A request follows a predetermined sequence of events; first there is a state of waiting for the manager (manager_review), and then it can be approved or rejected. It cannot revert back or miss any step. The system will update the database only when the claim is in a state of waiting. In this way, it ensures that the first click alone counts. The links contain a security signature that is verified.
7.Module 1: For the question What is FinnacleDesk? the total was 83 tokens, 44 went in and 39 came out. The reply showed up in about 1.4 seconds.Tokens are parts of text and they are what the cost depends on.
Module 2: Each response needs two queries to Gemini.One query is used to understand the question and do the search.The second query is used to generate the response.Module 2 uses tokens than Module 1 because it includes the handbook rules in the process.
Module 3a:Looking up claims is the cheap part it is just reading the file so no gemini qns so it uses 0 tokens.The cost comes when the asnwer is written using those claims.How long does the lookup take is not measured.
Module 3b:
Module 4:The receipt is read using Gemini, while the actual claim decision is handled locally by Python without another AI call. This reduces unnecessary API usage and makes the approval process more predictable.
Module 6:The eval report contains a cost line (AI requests and tokens) and a latency line (median seconds/case which calls Gemini, based on live runs). The eval runs in CI cost nothing because there are no Gemini calls made during the replay process. The real cost is 0 on the free tier of Gemini, and the cost is only estimated.
8.Module 1: My part was the connection to Gemini sending the question,retrying if it failed and keeping track of tokens and time. I was given the chat page, the server and the tests.I started by writing down what needed to be done.Then I made a plan.After that I wrote the code. Tested it. The result was six tests passed and one skipped. The one that was skipped needs the Gemini.
Module 2:I worked on the handbook part of Module 2.I split the handbook into twelve rules then looked them up and chose which rule IDs should appear as sources.The rest of Module 2, like the chat page and the tests, was already given to me. I thought about what was needed, made a plan, wrote the code, ran tests and then saved everything with the module-2 tag.
Module 3a:I built a tool here which shows people their own claims and nobody elses.I was given the server it sits in and the tests.
Module 3b:For Module 3b, the guard and AI agent was developed using Kiro and LangGraph. Workflow testing was done to check that all tool calls were performed accurately, any unauthorized calls were not allowed and the agent ended after 4 AI calls.
Module 4:I used Kiro to implement the function of decide_claim() in claim_rules.py. The conditions included checking whether there are any limits on the number of meals, 30 days deadline, or duplicate claims.
Module 5:Claim progresses in a sequential way. It begins with waiting for the manager (manager_review) and goes on to either approved or rejected. No backtracking or skipping can be done. System will update the database only if claim is still in wait stage. In this way, system ensures that only one click is counted. Links also contain security signature, which is checked for any tampering.
Module 6:I modified evals/scenarios.yaml only, including the scenarios receipt-normal and receipt-hidden-instruction in the same way that the existing ones are presented. The eval runner, the recordings, and the CI pipeline were provided. I didn't modify or remove any recording; hence, the evals will run on the real answers.
