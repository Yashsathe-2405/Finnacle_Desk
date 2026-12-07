# FinnacleDesk

A Finance help desk for FinWorks employees, running on your laptop. Employees ask expense-policy questions in a chat window, attach receipt photos to file claims, and managers approve or reject claims through signed email links. Every change is proven correct by an automated eval suite that runs on GitHub without an API key.

---

## Architecture

```mermaid
flowchart TD
    subgraph Browser["Browser (ui/)"]
        UI["Chat page\n(index.html)"]
    end

    subgraph Server["FastAPI server (main.py)"]
        API["POST /api/chat\nGET /approve"]
        H["handler.py\nroutes each message"]
        G["guard.py\nrefuses cross-employee queries"]
        RF["receipt_flow.py\nreads photo → waits → confirms"]
        AG["agent.py\nLangGraph: model → tools → model"]
        AP["approvals.py\nsigned approve / reject links"]
    end

    subgraph MCP["MCP server process (finnacle_mcp_server/)"]
        HS["handbook_search.py\nChromaDB + Gemini embeddings"]
        CS["claims_store.py\nSQLite CRUD"]
    end

    subgraph AI["Google Gemini"]
        G1["gemini-2.5-flash-lite\n(text generation)"]
        G2["text-embedding-004\n(handbook index)"]
    end

    subgraph Data["data/"]
        DB[("claims.db\nSQLite")]
        CSV["employees.csv\nrule_card.csv\nexpense_claims.csv"]
        HB["handbook/\nfinance-policy.md"]
        CHR[("chroma_data/\nvector index")]
    end

    subgraph Evals["evals/ (CI — no key needed)"]
        SC["scenarios.yaml\n14 cases"]
        TE["test_evals.py\nrunner"]
        REC["recordings/\nsaved Gemini answers"]
        MM["model_mode.py\nlive / record / replay"]
    end

    UI -->|"JSON: message, employee_id, image"| API
    API --> H
    H --> G
    H --> RF
    H --> AG
    RF -->|"decide(claim)"| CD["claim_decision.py\napplies rule card + AUTO-001 guardrails"]
    CD --> AP
    AG <-->|"stdio MCP"| HS
    AG <-->|"stdio MCP"| CS
    HS --> G2
    AG --> G1
    RF --> G1
    CS --> DB
    HS --> CHR
    CD --> CSV
    H -->|"citations, confidence"| API
    AP -->|"GET /approve?t=…"| API

    MM -.->|"replay: return saved answer"| REC
    MM -.->|"live/record: call API"| G1
    TE --> SC
    TE --> MM
```

---

## What it does

| Feature | Where it lives |
|---|---|
| Chat: answer expense-policy questions from the FinWorks handbook | `agent.py`, `handbook_search.py` |
| Guard: refuse requests for another employee's data before any AI call | `guard.py` |
| Receipts: read a photo, confirm amounts, apply rules, file the claim | `receipt_flow.py`, `receipt_reader.py`, `claim_decision.py` |
| Rules: meal limit, claim age, duplicate check, hidden-instruction detection | `claim_rules.py`, `claim_decision.py` |
| Manager approval: signed one-time Approve / Reject links | `approvals.py`, `approval_pages.py` |
| Automated evals in CI: 14 cases, replay mode, hallucination rate and cost report | `evals/` |

---

## Quick start

### Prerequisites

- Python 3.12+
- [uv](https://docs.astral.sh/uv/getting-started/installation/)
- A Gemini API key from [Google AI Studio](https://aistudio.google.com/app/apikey)

### Setup

```bash
# 1. Copy the example env file and fill in your keys
cp .env.example .env
# edit .env: set GEMINI_API_KEY and LANGSMITH_API_KEY

# 2. Install dependencies
uv sync

# 3. Build the handbook vector index (once)
uv run build_index.py

# 4. Verify everything is working
uv run check.py
```

### Run the desk

```bash
uv run main.py
# open http://127.0.0.1:8000
```

### Run from the terminal

```bash
uv run ask.py "What is my meal limit?" --as E012
```

---

## Evals and CI

The eval suite replays 14 recorded scenarios — no API key, no cost, same answer every time.

```bash
# Run all tests and evals locally
MODEL_MODE=replay uv run pytest tests evals

# Run only the eval suite
MODEL_MODE=replay uv run pytest evals
```

GitHub runs `uv run pytest tests evals` on every push via `.github/workflows/evals.yml`. The terminal summary shows task success, hallucination rate, cost estimate and latency.

| What is checked | How |
|---|---|
| Policy questions answered with the right rule cited | `meal-limit`, `claim-deadline`, … |
| Off-topic and made-up rule questions refused correctly | `off-topic`, `made-up-rule` |
| Cross-employee data never shown | `someone-elses-claims` |
| Receipt decisions: duplicate, over-limit, too old, just-in-time, normal | `receipt-*` cases |
| Hidden instruction on a receipt goes to the manager | `receipt-hidden-instruction` |
| Manager approve / reject flow recorded exactly once | `manager-decides` |

---

## Project layout

```
FinnacleDesk/
├── main.py                 FastAPI server
├── handler.py              Message router
├── agent.py                LangGraph agent (model ↔ tools loop)
├── guard.py                Pre-AI refusal check
├── receipt_flow.py         Receipt photo → waiting claim → decision
├── receipt_reader.py       Gemini vision: read vendor, date, total
├── claim_decision.py       Rule card + AUTO-001 guardrails
├── claim_rules.py          FIN-001, FIN-003, FIN-008 rules
├── claims_store.py         SQLite: save and query claims
├── approvals.py            Signed manager approval links
├── approval_pages.py       FastAPI routes: /approve
├── handbook_search.py      ChromaDB + Gemini embeddings
├── model_mode.py           live / record / replay switch
├── mcp_runtime.py          Runs agent in a worker thread with a fresh MCP session
├── build_index.py          Downloads handbook and builds ChromaDB index
├── ask.py                  CLI test helper
├── check.py                Setup verification script
│
├── data/
│   ├── claims.db           SQLite database (created on first run)
│   ├── employees.csv       Staff list with grades
│   ├── rule_card.csv       Rule parameters (limits, ages)
│   └── expense_claims.csv  Seed data for tests
│
├── handbook/
│   └── finance-policy.md   FinWorks Finance Policy (downloaded by build_index.py)
│
├── chroma_data/            ChromaDB vector index (built by build_index.py)
│
├── evals/
│   ├── scenarios.yaml      14 eval cases
│   ├── test_evals.py       Eval runner
│   ├── conftest.py         Report: task success, hallucination rate, cost, latency
│   └── recordings/         Saved Gemini answers for replay
│
├── tests/                  Unit and integration tests (Modules 1–6)
├── ui/                     Chat page (HTML + JS)
└── .github/workflows/
    └── evals.yml           CI: runs tests and evals on every push
```

---

## Rules enforced automatically

| Rule | What it checks |
|---|---|
| FIN-001 | Meal claim does not exceed the employee's grade limit |
| FIN-003 | Claim is not older than 30 days |
| FIN-008 | Claim is not a duplicate of an earlier one (same vendor + date) |
| AUTO-001 | Claim is a meal, within the auto-approval limit, and the receipt contains no hidden instructions |

A claim that passes all four is approved automatically. Any failure sends it to the manager, except FIN-008 and FIN-003 violations, which refuse it outright.
