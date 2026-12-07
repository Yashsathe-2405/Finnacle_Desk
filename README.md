# FinnacleDesk

**An AI-powered finance help desk for FinWorks employees.**

FinnacleDesk runs locally and gives employees one place to ask expense-policy questions, submit receipts, and check the status of their claims. Managers can approve or reject claims through signed email links.

The project combines a Gemini-powered assistant with deterministic Python business rules. AI helps understand questions and read receipt details; Python applies the finance rules and decides whether a claim can be auto-approved or needs a manager.

## Contents

- [Features](#features)
- [How it works](#how-it-works)
- [Architecture](#architecture)
- [Technology](#technology)
- [Project structure](#project-structure)
- [Getting started](#getting-started)
- [Running the application](#running-the-application)
- [Running tests and evals](#running-tests-and-evals)
- [Rules enforced automatically](#rules-enforced-automatically)
- [Security and limitations](#security-and-limitations)

## Features

| Feature | Description | Main files |
|---|---|---|
| Policy chat | Answers employee questions using the FinWorks finance handbook and provides policy references | `agent.py`, `handbook_search.py` |
| Employee data guard | Blocks attempts to access another employee's claim information before the AI agent runs | `guard.py` |
| Receipt processing | Reads receipt images, lets the employee confirm details, and sends the claim through rule checks | `receipt_flow.py`, `receipt_reader.py` |
| Rule-based decisions | Checks meal limits, claim age, duplicates, and receipt instructions using Python logic | `claim_rules.py`, `claim_decision.py` |
| Manager approval | Provides signed one-time links for managers to approve or reject claims | `approvals.py`, `approval_pages.py` |
| Automated evaluation | Runs 14 recorded scenarios and reports task success, hallucination rate, estimated cost, and latency | `evals/` |

## How it works

### 1. Policy questions

1. An employee sends a message from the browser chat.
2. The FastAPI application passes it to the message handler.
3. The guard checks whether the request is trying to access another employee's data.
4. The LangGraph agent can use MCP tools to search the finance handbook or retrieve the current employee's claims.
5. The response is returned to the chat, with policy references where applicable.

### 2. Receipt submission

1. The employee attaches a receipt photo in the chat.
2. Gemini reads the receipt details, such as vendor, date, and total.
3. The employee can review and confirm the extracted information.
4. Python applies the finance rule card and the `AUTO-001` guardrails.
5. A claim that satisfies the automatic approval conditions can be approved automatically. Cases that need human judgement are sent to a manager; hard rule violations can be rejected.

### 3. Manager decision

Managers receive signed approval or rejection links. The approval endpoint processes the decision and is designed to ensure that a decision link is used only once.

## Architecture

The diagram below shows the main application components and how requests move between them.

```mermaid
flowchart TD
    subgraph Browser["Browser — ui/"]
        UI["Chat page<br/>index.html"]
    end

    subgraph Server["FastAPI application — main.py"]
        API["API routes<br/>POST /api/chat · GET /approve"]
        H["handler.py<br/>Message router"]
        G["guard.py<br/>Cross-employee access guard"]
        RF["receipt_flow.py<br/>Receipt workflow"]
        AG["agent.py<br/>LangGraph agent"]
        AP["approvals.py / approval_pages.py<br/>Signed manager decisions"]
        CD["claim_decision.py<br/>Deterministic claim decision"]
    end

    subgraph MCP["MCP server process"]
        HS["handbook_search.py<br/>ChromaDB retrieval"]
        CS["claims_store.py<br/>Claim data access"]
    end

    subgraph AI["Google Gemini"]
        GM["gemini-2.5-flash-lite<br/>Text and receipt understanding"]
        EM["text-embedding-004<br/>Handbook embeddings"]
    end

    subgraph Data["Local project data"]
        DB[("claims.db<br/>SQLite")]
        CSV["employees.csv<br/>rule_card.csv<br/>expense_claims.csv"]
        HB["handbook/<br/>finance-policy.md"]
        CHR[("chroma_data/<br/>Vector index")]
    end

    subgraph Evals["Evaluation and CI"]
        SC["scenarios.yaml<br/>14 scenarios"]
        TE["test_evals.py<br/>Eval runner"]
        REC["recordings/<br/>Recorded answers"]
        MM["model_mode.py<br/>Live / record / replay"]
        CI["GitHub Actions<br/>evals.yml"]
    end

    UI -->|"message · employee_id · image"| API
    API --> H
    H --> G
    H --> RF
    H --> AG
    RF --> CD
    CD --> AP
    AG <-->|"stdio MCP"| HS
    AG <-->|"stdio MCP"| CS
    HS --> EM
    AG --> GM
    RF --> GM
    CS --> DB
    HS --> CHR
    CD --> CSV
    HB --> HS
    AP -->|"approve / reject link"| API
    API -->|"response and references"| UI

    MM -.->|"Replay saved responses"| REC
    MM -.->|"Live or record mode"| GM
    TE --> SC
    TE --> MM
    CI --> TE
```

For the editable source and a component-by-component explanation, see [`docs/architecture.mmd`](docs/architecture.mmd) and [`docs/architecture.md`](docs/architecture.md).

## Technology

| Area | Technology |
|---|---|
| Backend API | Python, FastAPI |
| Agent workflow | LangGraph |
| Model | Google Gemini (`gemini-2.5-flash-lite`) |
| Handbook retrieval | ChromaDB and Gemini embeddings (`text-embedding-004`) |
| Tool integration | Model Context Protocol (MCP) |
| Claim storage | SQLite |
| Browser interface | HTML and JavaScript |
| Testing and evaluation | Pytest, recorded eval scenarios |
| CI | GitHub Actions |
| Dependency management | `uv` |

## Project structure

```text
FinnacleDesk/
├── main.py                  # FastAPI application
├── handler.py               # Routes incoming chat messages
├── agent.py                 # LangGraph agent and tool loop
├── guard.py                 # Pre-agent employee-data guard
├── receipt_flow.py          # Receipt submission workflow
├── receipt_reader.py        # Gemini receipt extraction
├── claim_decision.py        # Rule-based claim decision
├── claim_rules.py           # Finance rule definitions
├── claims_store.py          # SQLite claim storage and queries
├── approvals.py             # Signed manager decision links
├── approval_pages.py        # Manager approval routes
├── handbook_search.py       # Handbook retrieval
├── mcp_runtime.py           # MCP session/runtime management
├── model_mode.py            # Live / record / replay mode
├── build_index.py           # Builds handbook vector index
├── ask.py                   # Command-line chat helper
├── check.py                 # Setup verification
├── data/
│   ├── claims.db            # Created locally
│   ├── employees.csv
│   ├── rule_card.csv
│   └── expense_claims.csv
├── handbook/
│   └── finance-policy.md
├── chroma_data/             # Generated vector index
├── evals/
│   ├── scenarios.yaml       # 14 evaluation scenarios
│   ├── test_evals.py
│   ├── conftest.py
│   └── recordings/
├── tests/                   # Unit and integration tests
├── ui/                      # Browser chat interface
└── .github/
    └── workflows/
        └── evals.yml        # CI workflow
```

## Getting started

### Prerequisites

- Python 3.12 or later
- [`uv`](https://docs.astral.sh/uv/getting-started/installation/)
- A Gemini API key from [Google AI Studio](https://aistudio.google.com/app/apikey)

### 1. Clone the repository

```bash
git clone https://github.com/Yashsathe-2405/Finnacle_Desk.git
cd Finnacle_Desk
```

### 2. Configure environment variables

Copy the example environment file:

**Windows PowerShell**
```powershell
Copy-Item .env.example .env
```

**macOS / Linux**
```bash
cp .env.example .env
```

Open `.env` and add the credentials required by your local setup:

```env
GEMINI_API_KEY=your_gemini_api_key
LANGSMITH_API_KEY=your_langsmith_api_key
LANGSMITH_TRACING=true
LANGSMITH_PROJECT=finnacledesk
```

Keep `.env` private. Do not commit API keys or other secrets to GitHub. LangSmith tracing is for observability; if your local configuration makes it optional, you can leave it disabled when you do not need tracing.

### 3. Install dependencies

```bash
uv sync
```

### 4. Build the handbook index

Run this once after setup, and again whenever the handbook source changes:

```bash
uv run build_index.py
```

### 5. Check the setup

```bash
uv run check.py
```

## Running the application

Start the local server:

```bash
uv run main.py
```

Then open [http://127.0.0.1:8000](http://127.0.0.1:8000) in your browser.

You can also send a test question from the terminal:

```bash
uv run ask.py "What is my meal limit?" --as E012
```

The employee identifier shown here is for the project's local/demo workflow; it should not be treated as production authentication.

## Running tests and evals

FinnacleDesk includes ordinary software tests and AI response evaluations:

- **Tests** check whether application code and workflows behave as expected.
- **Evals** check the quality and safety of recorded or live model responses against defined scenarios.

The replay mode uses saved Gemini responses. This makes the evaluation repeatable and allows CI to run without making live Gemini calls or requiring an API key for the replayed model responses.

Run both suites locally:

```bash
MODEL_MODE=replay uv run pytest tests evals
```

Run only the eval suite:

```bash
MODEL_MODE=replay uv run pytest evals
```

**Windows PowerShell**

```powershell
$env:MODEL_MODE = "replay"
uv run pytest tests evals
```

GitHub Actions runs the configured tests and evals on pushes through `.github/workflows/evals.yml`. The evaluation report includes task success, hallucination rate, estimated cost, and latency. Replay-mode cost is not the same as the cost of a live Gemini request.

## Rules enforced automatically

| Rule | What it checks |
|---|---|
| `FIN-001` | The meal claim does not exceed the employee's grade-based limit |
| `FIN-003` | The claim is not older than 30 days |
| `FIN-008` | The claim is not a duplicate based on vendor and date |
| `AUTO-001` | The claim meets the automatic-approval conditions, including meal eligibility, the configured auto-approval limit, and no hidden receipt instructions |

A claim that meets the automatic-approval conditions can be auto-approved. Claims requiring judgement are routed to a manager. The project rules specify that `FIN-003` and `FIN-008` violations are rejected rather than sent for manager approval.

## Security and limitations

- The employee-data guard is intended to block cross-employee claim requests before they reach the AI agent.
- The employee identifier used in the local demo is not a substitute for a production identity and authentication system.
- Receipt extraction is performed by an AI model, so extracted fields should be reviewed by the employee before submission.
- Claim decisions are made by Python rule logic rather than by asking the language model to approve expenses.
- The project uses local/demo data and should not be considered a production finance or compliance system without additional security, privacy, deployment, and operational controls.
- Never commit `.env`, API keys, signing secrets, or real employee/financial data.

## Author

**Yash Sathe**  
GitHub: [Yashsathe-2405](https://github.com/Yashsathe-2405)
