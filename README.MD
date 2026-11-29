# FinTracker — AI Personal Finance & Spending Assistant

FinTracker is an AI-powered personal finance, budgeting, and spending assistant that combines deterministic financial analytics, budget planning, goal tracking, recurring-transaction forecasting, and a conversational AI copilot.

All financial calculations, aggregations, budget statuses, goal projections, and forecasts are computed deterministically by backend services and SQL—never by the LLM.

## Documentation

This repository separates backend and frontend documentation into their respective folders:

- **Backend (`app/`):** [app/README.md](app/README.md) — FastAPI REST API, domain logic, database models, Alembic migrations, AI tools, and backend test suite.
- **Frontend (`frontend/`):** [frontend/README.md](frontend/README.md) — React + TypeScript + Vite dashboard, transaction explorer, analytics views, and AI copilot UI.

## Table of contents

- [Core capabilities](#core-capabilities)
- [Technology stack](#technology-stack)
- [Repository structure](#repository-structure)
- [Backend (`app/`)](#backend-app)
- [Frontend (`frontend/`)](#frontend-frontend)
- [Local development setup](#local-development-setup)
- [Docker Compose](#docker-compose)
- [Security and data integrity](#security-and-data-integrity)

## Core capabilities

- **Transaction ledger & categorization:** Track income and expenses (`manual`, `recurring`, `import`), filter by date/category/currency/status, and manage system or custom categories.
- **Deterministic analytics & forecasting:** Monthly, quarterly, and yearly spending summaries, category breakdowns, largest expenses, trends, period comparisons, and month-end projections.
- **Budgets, goals & recurring rules:** Monthly category budgets, four goal types (`savings_target`, `spending_cap`, `income_target`, `sinking_fund`), recurring pattern detection, and idempotent materialization.
- **Conversational AI copilot:** Read-only tool-calling assistant backed by verified backend analytics and planning services.

## Technology stack

| Layer | Technologies |
|---|---|
| **Backend (`app/`)** | Python, FastAPI, Uvicorn, SQLAlchemy 2.x, Alembic, Pydantic Settings, SQLite / PostgreSQL, Pytest |
| **Frontend (`frontend/`)** | React 18, TypeScript, Vite, Tailwind CSS, React Router, Axios, Recharts, Lucide Icons |

## Repository structure

```text
fintracker/
├── app/                    # Backend API, domain logic, DB migrations, AI agent & tests
│   └── README.md           # Backend documentation
├── frontend/               # React + TypeScript + Vite web application
│   └── README.md           # Frontend documentation
├── docker-compose.yml      # Multi-service container orchestration
├── alembic.ini             # Root Alembic configuration
├── pytest.ini              # Root Pytest configuration
├── requirements.txt        # Root Python dependency reference
├── seed_demo_data.py       # Demo data seeding entrypoint
└── README.MD               # Top-level repository overview
```

## Backend (`app/`)

The FastAPI backend owns persistence, authentication, deterministic financial calculations, and the AI assistant.

```text
app/
├── api/                    # Versioned /api/v1 routes & dependencies
├── core/                   # Config, security (JWT/hashing), errors, logging
├── domain/                 # Pure Python Period, Money (Decimal), and enums
├── db/                     # SQLAlchemy session, ORM models, seeders, Alembic migrations
├── repositories/           # User-scoped database queries
├── schemas/                # Pydantic request/response DTOs
├── services/               # Business rules (analytics, budgets, goals, recurring, forecast, overview)
├── ai/                     # LLM agent, system prompts, and read-only financial tools
├── scripts/                # Demo seeders
├── tests/                  # Unit, API, isolation, and AI tool tests
├── Dockerfile
├── requirements.txt
└── README.md               # Full backend documentation
```

👉 See **[app/README.md](app/README.md)** for backend architecture diagrams, API endpoints, data models, migrations, and testing details.

## Frontend (`frontend/`)

The React + TypeScript frontend provides the dashboard, transaction ledger, analytics views, and AI copilot chat interface.

```text
frontend/
├── public/                 # Static public assets
├── src/
│   ├── assets/             # App assets
│   ├── components/         # UI components (analytics, assistant, common, dashboard, layout, transactions)
│   ├── pages/              # DashboardPage, TransactionsPage, AnalyticsPage, AssistantPage
│   ├── services/           # Axios API clients (api, transactionsApi, analyticsApi, assistantApi)
│   ├── types/              # TypeScript interfaces
│   ├── App.tsx             # Router and layout shell
│   └── main.tsx            # Entry point
├── Dockerfile
├── package.json
├── vite.config.ts          # Vite dev server & /api proxy to backend
└── README.md               # Full frontend documentation
```

👉 See **[frontend/README.md](frontend/README.md)** for frontend scripts, folder details, and environment setup.

## Local development setup

### 1. Run the Backend (`app/`)

```powershell
# Create and activate a virtual environment
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1

# Install dependencies
pip install -r app/requirements.txt

# Configure environment variables
Copy-Item app/.env.example app/.env

# Run database migrations and optional demo seed data
cd app
alembic upgrade head
cd ..
python -m app.scripts.seed_demo_data

# Start FastAPI server
uvicorn app.main:app --reload --port 8000
```

- Swagger UI: `http://127.0.0.1:8000/docs`
- Health check: `http://127.0.0.1:8000/health`

Run backend tests:

```powershell
pytest app/tests -v
```

### 2. Run the Frontend (`frontend/`)

In a separate terminal:

```powershell
cd frontend
pnpm install
pnpm run dev
```

- Frontend dev server: `http://localhost:5173` (proxies `/api` requests to `http://127.0.0.1:8000`).

## Docker Compose

You can also start the stack using [docker-compose.yml](docker-compose.yml):

```bash
docker compose up --build
```

## Security and data integrity

- **Secrets:** Keep credentials in `app/.env` (or a secret manager); never commit real keys or put secrets in frontend code.
- **User scoping:** Every repository query and AI tool execution is scoped to the authenticated user.
- **Monetary precision:** Monetary values use `Decimal` / `NUMERIC(14, 2)`—never binary floating-point.
- **Read-only AI:** The assistant uses read-only tools only and treats merchant names, notes, and titles as untrusted text.
