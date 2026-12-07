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

1.Frontend (React): Provides the chat interface where employees interact with the system.
Backend (FastAPI): Handles API requests, manages business logic and connects the frontend with the AI services.
Knowledge Base (ChromaDB): Stores Finance handbook information as vector embeddings and retrieves relevant information using similarity search.
AI Model (Gemini): Generates responses based on the user's question and the retrieved handbook context.


2.I check whether the AI's answer is supported by the actual handbook rule. The answer should quote the correct rule ID instead of making up its own rule.
We also have code that removes or rejects made-up rule IDs, so the AI cannot simply give an incorrect rule reference.
We run evals to check whether the AI gives correct answers in different situations. In Module 6, GitHub runs these checks on every push, helping us catch mistakes before they go unnoticed.


3.The agent is designed to answer questions about an employee's own expense claims. If someone asks for another employee's details, the guard checks it first and blocks the request before it even reaches Gemini.
The agent works in a loop where Gemini decides which tool is needed, the system runs that tool and sends the result back to the model. I've also added a limit of 4 AI calls so it doesn't keep running endlessly or waste API usage.
The agent can check claims and provide information, but it cannot approve or reject them. For example, when Karan asks about his last claim, it can show his claim status, but the final approval is still handled by the manager.


4. Automatic Retry: The system retries failed API requests using Tenacity with a delay between attempts.
Rate Limit Handling: If the API quota or rate limit is exceeded, the system handles the error instead of repeatedly calling the API.
Graceful Error Handling: If the API still fails, the application logs the error and provides a user-friendly response without crashing.


5. The model gets the employee's question and the relevant expense claim details from our sample CSV file.
The employee ID comes from the system, not from the chat message. This way, users cannot simply mention someone else's ID to see their expense details.
We are using dummy data for this module, so no real employee information is exposed. I think this is the right approach because expense claims are private and each employee should only see their own records.


6.My system uses a set to check whether a receipt is already present in the employee's earlier claims. It compares the vendor name and expense date, which makes duplicate checking quick and efficient.
The important thing is that Gemini only reads the receipt and extracts the details. The actual approval or rejection decision is made by Python through `decide_claim()`, so the AI cannot approve a claim just because the receipt says it is pre-approved.
I have also followed a fail-safe approach. If something is incorrect, duplicated or doesn't clearly meet the rules, the claim is sent for manager review instead of being automatically approved.


7.he cost of one answer depends on the number of tokens used and how many times the AI model is called. We can check the actual cost in LangSmith.
The response time depends on the AI calls. For example, in Module 3b, the agent may need two or three AI calls to understand the question, use a tool and prepare the final answer.
We track the cost and response time in the eval report. This helps us understand how expensive and how slow each answer is.


8.I built FinnacleDesk, an AI-powered help desk for the Finance team. It helps employees ask questions about company policies, check their expense claims and submit receipts through a chat interface.
I worked on it module by module, starting with the basic help desk and gradually adding features like handbook search, MCP tools, an AI agent, receipt processing and claim decisions. I used Gemini for AI tasks and Python for the actual business rules.
I used Kiro to understand requirements, plan and implement each feature. After completing each module, I ran tests, checked the results, fixed issues and pushed the changes to GitHub. In the final module, I also added evals and GitHub Actions to check that the AI was giving reliable answers after every push.
Overall, I learned how to build, test and improve an AI application step by step, rather than just connecting an AI model to a chatbot.
