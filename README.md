# AI Customer Support Ticket Automation

A multi-agent **Agentic AI** system that takes a customer support ticket from
submission to resolution automatically — classification, sentiment, priority,
knowledge retrieval, routing, response drafting, escalation, and analytics —
using a Coordinator Agent that orchestrates 8 specialist agents.

Runs in **two modes**, no configuration required:

| Mode | Trigger | How it works |
|---|---|---|
| 🟢 Live LLM | `.env` has `OPENAI_API_KEY` | Every agent calls the OpenAI API with the prompts in `/prompts` |
| 🟡 Offline demo | no key configured | Every agent falls back to transparent rule-based/keyword heuristics — the whole app still works end-to-end |

---

## 1. Setup (VS Code)

```bash
# 1. Open this folder in VS Code
code AI-Customer-Support-Agent

# 2. Create a virtual environment
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. (Optional) enable live LLM mode
cp .env.example .env
# then edit .env and paste your OPENAI_API_KEY

# 5. Run the app
streamlit run app.py
```

The app opens at `http://localhost:8501`. The SQLite database and knowledge
base are created and seeded automatically on first run — nothing else to set up.

### Quickest way to see it work
1. Go to **New Ticket** in the sidebar → submit the pre-filled example → watch
   every agent's output stream in, including the full execution trace.
2. Go to **Admin Settings** → click **"Ingest sample_tickets.csv"** to bulk-run
   the 8 sample tickets in `data/sample_tickets.csv` through the pipeline.
3. Go to **Analytics** to see category/priority/sentiment charts and SLA metrics.

---

## 2. Project Structure

```
AI-Customer-Support-Agent/
├── app.py                     # Streamlit entrypoint / dashboard
├── requirements.txt
├── .env.example
├── config/settings.py         # Env vars, categories, SLA rules, paths
├── database/
│   ├── schema.sql             # tickets, customers, departments, responses,
│   │                          # knowledge_base, analytics_log tables
│   └── db.py                  # SQLite connection + CRUD helpers
├── services/
│   ├── llm_service.py         # OpenAI wrapper w/ offline fallback
│   └── vector_db.py           # TF-IDF knowledge-base retrieval (RAG-lite)
├── agents/                    # One file per agent (see below)
├── crew/pipeline.py           # Wires CoordinatorAgent + DB together
├── prompts/                   # System prompts for each LLM-backed agent
├── data/                      # sample_tickets.csv, knowledge_base.json,
│                              # department_mapping.json
├── utils/                     # constants.py (keyword banks), helpers.py
├── pages/                     # Streamlit multi-page UI
│   ├── 1_New_Ticket.py
│   ├── 2_Ticket_Status.py
│   ├── 3_Analytics.py
│   ├── 4_Knowledge_Base.py
│   └── 5_Admin_Settings.py
└── tests/                     # pytest unit + integration tests
```

---

## 3. Agents

| Agent | File | Role |
|---|---|---|
| Coordinator Agent | `agents/coordinator_agent.py` | Orchestrates all other agents in sequence and aggregates results |
| Classification Agent | `agents/classification_agent.py` | Assigns one of 9 categories (Billing, Technical, Refund, Login, Shipping, Account, Subscription, Complaint, General Inquiry) |
| Sentiment Agent | `agents/sentiment_agent.py` | Detects Positive / Neutral / Negative / Angry / Frustrated |
| Priority Agent | `agents/priority_agent.py` | High / Medium / Low, using sentiment + VIP status + keywords |
| Knowledge Retrieval Agent | `agents/knowledge_agent.py` | TF-IDF search over the knowledge base (RAG-lite) |
| Routing Agent | `agents/routing_agent.py` | Maps category → team (Billing / Technical / Customer Success / Sales / Refund / Admin) |
| Response Generation Agent | `agents/response_agent.py` | Drafts an empathetic, KB-grounded reply |
| Escalation Agent | `agents/escalation_agent.py` | Flags tickets needing human review |
| Analytics Agent | `agents/analytics_agent.py` | SLA compliance, resolution time, escalation/automation rate |

Each agent file's docstring documents its **Role / Goal / Backstory / Tools /
Decision criteria** — matching the standard CrewAI agent-definition format —
so it can be dropped directly into a `Agent(role=..., goal=..., backstory=...)`
constructor if you want to swap in real CrewAI/LangGraph orchestration later
(see the note at the top of `crew/pipeline.py`).

---

## 4. Database Schema

See `database/schema.sql` for full DDL. Core tables: `tickets`, `customers`,
`departments`, `responses`, `knowledge_base`, `analytics_log`.

---

## 5. Running Tests

```bash
pip install pytest
pytest tests/ -v
```

Tests run entirely offline (they exercise the rule-based fallback path), so
no API key is required to validate the system.

---

## 6. Moving to Production

- **Real vector search**: swap `services/vector_db.py`'s TF-IDF index for
  `sentence-transformers` embeddings + FAISS/ChromaDB — the `retrieve()`
  function signature stays identical.
- **Real CrewAI/LangGraph**: each `agents/*.py` class's `run()` method maps
  directly onto a CrewAI `Tool` or LangGraph node; `crew/pipeline.py` maps
  onto a `Crew(process=Process.sequential).kickoff()` call or a
  `StateGraph` invocation.
- **Postgres**: `database/db.py` uses plain SQL, so migrating from SQLite to
  PostgreSQL means swapping the `sqlite3.connect()` call for `psycopg2`/
  `asyncpg` and adjusting the `datetime('now')` calls to `NOW()`.
- **Channels**: `services/notification_service.py` (SMTP/Slack/Jira/Zendesk)
  can be added alongside `llm_service.py` to actually send the generated
  responses rather than just store them.

---

## 7. Deployment

Any of these work unmodified since the app is a single Streamlit entrypoint:

```bash
# Docker
docker build -t support-agent .
docker run -p 8501:8501 --env-file .env support-agent

# Streamlit Community Cloud / Render / Railway
# → point at app.py, set OPENAI_API_KEY as a secret/env var
```

A minimal `Dockerfile`:
```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY . .
RUN pip install --no-cache-dir -r requirements.txt
EXPOSE 8501
CMD ["streamlit", "run", "app.py", "--server.port=8501", "--server.address=0.0.0.0"]
```
"# AI-Customer-Support-Ticket-Automation" 
"# AI-Customer-Support-Ticket-Automation" 
"# AI-Customer-Support-Ticket-Automation" 
