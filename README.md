# Field Service Dispatch Agent 

An AI-powered dispatch optimization agent that automates field service scheduling using **Claude tool-calling**, multi-turn conversational reasoning, guardrails, and a real-time KPI dashboard.

Built to mirror how a human dispatcher works — accepting natural language queries, reasoning over technician availability, job urgency, and parts inventory, then recommending optimal assignments with full explanations.

---

## Demo

> **Dispatcher:** "Who should handle the 2pm AC repair at 123 Main St? Customer is a Premier member."  
> **Agent:** "I recommend Sarah Chen (Tech #T002). She's 4.2 miles away, certified for HVAC, has the required parts in her van, and has a 4.9 rating for AC repairs. ETA: 18 min. Confidence: High."

---

## ![Demo](docs/preview.png)

## Architecture

```
┌─────────────────────────────────────────────────────────┐
│                   React + TypeScript UI                  │
│          (Dispatcher Chat + KPI Dashboard)               │
└──────────────────────┬──────────────────────────────────┘
                       │ REST / SSE
┌──────────────────────▼──────────────────────────────────┐
│               FastAPI Backend (Python)                   │
│                                                          │
│  ┌─────────────────────────────────────────────────┐    │
│  │           Claude Agent Loop                      │    │
│  │  - Tool calling (6 tools)                       │    │
│  │  - Multi-turn conversation                      │    │
│  │  - Guardrails + confidence scoring              │    │
│  │  - Decision logging + audit trail               │    │
│  └─────────────────────────────────────────────────┘    │
│                                                          │
│  Tools: get_technicians | travel_time | parts_check      │
│         customer_history | assign_job | get_open_jobs    │
└──────────────────────┬──────────────────────────────────┘
                       │
┌──────────────────────▼──────────────────────────────────┐
│           PostgreSQL (jobs, technicians,                  │
│           assignments, audit_log, metrics)               │
└─────────────────────────────────────────────────────────┘
```

---

## Key Features

| Feature | Description |
|---|---|
| **Agent Loop** | Claude iteratively calls tools until it can make a confident dispatch recommendation |
| **Tool Calling** | 6 purpose-built tools for technician lookup, travel estimation, parts inventory, customer history |
| **Guardrails** | Low-confidence decisions are flagged for human review; hard blocks on rule violations |
| **Evaluation Logging** | Every decision logged with reasoning, confidence score, tool calls used |
| **KPI Dashboard** | Real-time metrics: dispatch time, utilization rate, SLA compliance, escalation rate |
| **Audit Trail** | Full replay of every agent decision for compliance and debugging |

---

## Tech Stack

**Backend:** Python 3.11, FastAPI, SQLAlchemy, PostgreSQL, Anthropic Claude API  
**Frontend:** React 18, TypeScript, Tailwind CSS, Recharts  
**Infrastructure:** Docker, Docker Compose  
**AI:** Claude claude-sonnet-4-20250514 with tool use, streaming responses  

---

## Quick Start

### Prerequisites
- Docker & Docker Compose
- Anthropic API key ([get one here](https://console.anthropic.com))

### 1. Clone the repo
```bash
git clone https://github.com/YOUR_USERNAME/dispatch-agent.git
cd dispatch-agent
```

### 2. Set environment variables
```bash
cp .env.example .env
# Edit .env and add your ANTHROPIC_API_KEY
```

### 3. Run with Docker Compose
```bash
docker compose up --build
```

### 4. Open the app
- **Dispatcher UI:** http://localhost:3000
- **API docs:** http://localhost:8000/docs
- **KPI Dashboard:** http://localhost:3000/dashboard

### 5. Seed demo data (optional)
```bash
docker compose exec backend python -m app.db.seed
```

---

## Running Locally (without Docker)

### Backend
```bash
cd backend
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt

# Set env vars
export ANTHROPIC_API_KEY=your_key_here
export DATABASE_URL=postgresql://user:password@localhost:5432/dispatch_db

# Run migrations
alembic upgrade head

# Seed data
python -m app.db.seed

# Start server
uvicorn app.main:app --reload --port 8000
```

### Frontend
```bash
cd frontend
npm install
npm run dev     # http://localhost:3000
```

---

## Project Structure

```
dispatch-agent/
├── backend/
│   ├── app/
│   │   ├── agents/
│   │   │   ├── dispatch_agent.py      # Main Claude agent loop
│   │   │   └── guardrails.py          # Confidence scoring + rule checks
│   │   ├── tools/
│   │   │   ├── technician_tools.py    # get_technicians, travel_time
│   │   │   ├── job_tools.py           # get_open_jobs, assign_job
│   │   │   └── support_tools.py       # parts_check, customer_history
│   │   ├── models/
│   │   │   └── schema.py              # SQLAlchemy models
│   │   ├── routers/
│   │   │   ├── dispatch.py            # /api/dispatch endpoints
│   │   │   ├── jobs.py                # /api/jobs CRUD
│   │   │   └── metrics.py             # /api/metrics KPI data
│   │   ├── db/
│   │   │   ├── database.py            # DB connection
│   │   │   └── seed.py                # Demo data seeder
│   │   └── main.py                    # FastAPI app entry point
│   ├── tests/
│   │   ├── test_agent.py
│   │   └── test_tools.py
│   ├── alembic/                        # DB migrations
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── ChatInterface.tsx       # Dispatcher chat UI
│   │   │   ├── KPIDashboard.tsx        # Metrics + charts
│   │   │   ├── JobBoard.tsx            # Open jobs list
│   │   │   └── AuditLog.tsx            # Decision audit trail
│   │   ├── pages/
│   │   │   ├── index.tsx               # Main dispatcher view
│   │   │   └── dashboard.tsx           # KPI dashboard
│   │   └── hooks/
│   │       └── useDispatch.ts          # API integration hook
│   ├── package.json
│   └── Dockerfile
├── docker-compose.yml
├── .env.example
└── README.md
```

---

## API Reference

### `POST /api/dispatch/chat`
Send a dispatcher message to the agent.
```json
{
  "message": "Who should handle the 2pm AC repair on Oak Street?",
  "session_id": "session_abc123",
  "job_id": "job_001"
}
```

### `GET /api/metrics/kpis`
Returns current KPI snapshot.
```json
{
  "avg_dispatch_time_minutes": 4.2,
  "technician_utilization_rate": 0.78,
  "sla_compliance_rate": 0.94,
  "escalation_rate": 0.06,
  "jobs_dispatched_today": 47
}
```

### `GET /api/jobs/open`
Returns all unassigned service jobs.

### `GET /api/dispatch/audit`
Returns full audit log of agent decisions.

---

## Evaluation & Guardrails

The agent scores every recommendation before returning it:

| Confidence | Action |
|---|---|
| ≥ 0.85 | Auto-dispatch, log decision |
| 0.60–0.84 | Recommend with caveats, await confirmation |
| < 0.60 | Escalate to human dispatcher |

Hard blocks (always escalate):
- Technician not certified for appliance type
- Technician has active safety flag
- Customer requested specific technician unavailable

---

## Metrics Tracked

- **Avg dispatch decision time** — time from query to recommendation
- **Technician utilization rate** — % of working hours on jobs
- **SLA compliance rate** — % of jobs dispatched within target window
- **Escalation rate** — % of decisions flagged for human review
- **Parts availability accuracy** — tool prediction vs actual

---

## License


