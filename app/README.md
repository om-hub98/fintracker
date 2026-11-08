# FinTracker — Backend API & AI Service

FastAPI-powered deterministic financial backend with PayPal Sandbox checkout integration, SQLite/PostgreSQL storage, and AI tool-dispatching.

---

## Folder Structure

```text
app/
├── api/                    # API routes & dependency injection
│   ├── dependencies.py     # Auth & database session dependencies
│   └── routes/             # Route endpoints
│       ├── health.py       # GET /health & /
│       ├── transactions.py # CRUD & filters for transactions & categories
│       ├── analytics.py    # Deterministic aggregations & breakdowns
│       ├── payments.py     # PayPal order creation & capture
│       └── assistant.py    # Conversational AI question-answering
├── core/                   # Application core settings & infrastructure
│   ├── config.py           # Pydantic Settings configuration (loads .env)
│   ├── security.py         # User authentication & context resolution
│   └── logging.py          # Structured logging configuration
├── db/                     # Database setup & models
│   ├── session.py          # SQLAlchemy engine & session factory
│   ├── models.py           # User, Category, and Transaction tables
│   └── init_db.py          # Database bootstrapping & default seeders
├── integrations/           # External service clients
│   └── paypal/             # PayPal REST Orders V2 client
│       └── client.py       # OAuth2 token caching, order creation, capture
├── repositories/           # Database access layer
│   └── transaction_repository.py # Deterministic SQL aggregations & queries
├── schemas/                # Pydantic validation schemas
│   ├── transaction.py
│   ├── analytics.py
│   ├── payment.py
│   └── assistant.py
├── services/               # Core business logic services
│   ├── transaction_service.py
│   ├── analytics_service.py
│   ├── categorization_service.py
│   └── payment_service.py
├── ai/                     # AI assistant & tool definitions
│   ├── agent.py            # Natural language question router
│   ├── prompts.py          # System instructions & guardrails
│   └── tools/              # Read-only database-backed financial tools
│       ├── transaction_tools.py
│       └── analytics_tools.py
├── scripts/                # Database scripts & tools
│   └── seed_demo_data.py   # Populates realistic demo dataset
├── tests/                  # Pytest test suite
│   ├── conftest.py         # In-memory test fixtures
│   ├── test_health.py
│   ├── test_transactions.py
│   ├── test_analytics.py
│   ├── test_payments.py
│   └── test_assistant.py
├── .env.example            # Backend environment template
├── requirements.txt        # Backend Python dependencies
└── main.py                 # FastAPI application initialization
```

---

## Prerequisites

- **Python**: 3.12 or 3.13
- **Virtual Environment**: recommended (`venv` or `conda`)

---

## Getting Started

1. **Create and activate a virtual environment:**
   ```bash
   python -m venv .venv
   # Windows:
   .\.venv\Scripts\Activate.ps1
   # macOS/Linux:
   source .venv/bin/activate
   ```

2. **Install dependencies:**
   ```bash
   pip install -r app/requirements.txt
   ```

3. **Configure environment variables:**
   ```bash
   cp app/.env.example app/.env
   ```

4. **Seed sample data (optional):**
   ```bash
   python -m app.scripts.seed_demo_data
   ```

5. **Start the API server:**
   ```bash
   # From the app/ directory:
   uvicorn main:app --reload --port 8000
   # Or from the project root:
   uvicorn app.main:app --reload --port 8000
   ```
   - Interactive Swagger API docs: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)
   - ReDoc documentation: [http://127.0.0.1:8000/redoc](http://127.0.0.1:8000/redoc)
   - Health check: [http://127.0.0.1:8000/health](http://127.0.0.1:8000/health)

---

## Running Tests

Run the test suite using `pytest`:
```bash
pytest app/tests -v
```

---

## PayPal Sandbox Integration

- Set `PAYPAL_CLIENT_ID` and `PAYPAL_CLIENT_SECRET` in `.env`.
- If credentials are not provided or set to defaults, the backend automatically provides mock sandbox responses so local development is never blocked.

