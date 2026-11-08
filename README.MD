# FinTracker — AI Payment & Spending Assistant

FinTracker is an AI-powered budgeting and spending assistant that combines **PayPal Sandbox payments** with financial analytics and a conversational AI experience.

The goal is to let users explore transaction activity, understand spending patterns, and ask questions in natural language—while keeping financial calculations and payment verification in deterministic backend code.

> **Hackathon scope:** This project is designed around the requirement to integrate PayPal's developer platform (using its free Sandbox environment) with an AI tool, model, or platform. The PayPal integration is a core part of the product, not an unrelated add-on.

## Table of contents

- [Problem statement](#problem-statement)
- [MVP goals](#mvp-goals)
- [Proposed technology stack](#proposed-technology-stack)
- [System architecture](#system-architecture)
- [Payment flow](#payment-flow)
- [AI question-answering flow](#ai-question-answering-flow)
- [Backend structure](#backend-structure)
- [Initial API design](#initial-api-design)
- [Data model](#data-model)
- [Security and reliability](#security-and-reliability)
- [Implementation roadmap](#implementation-roadmap)
- [Local development setup](#local-development-setup)
- [Environment variables](#environment-variables)
- [Testing strategy](#testing-strategy)
- [Hackathon demonstration plan](#hackathon-demonstration-plan)
- [Scope and limitations](#scope-and-limitations)
- [References](#references)

## Problem statement

People often have transaction records but still need help answering practical questions such as:

- How much did I spend this month?
- Which categories account for most of my spending?
- What were my largest purchases?
- How does this month compare with the previous month?

Traditional dashboards provide charts and filters, but users may prefer asking questions in natural language. FinTracker combines transaction analytics with an AI assistant to make financial activity easier to explore.

## MVP goals

### 1. Transaction dashboard

- Show transactions recorded by FinTracker.
- Filter transactions by date, category, currency, and status.
- Show clearly defined income and expense totals.

### 2. PayPal Sandbox checkout

- Create an order through PayPal's Orders API.
- Let the user approve checkout through PayPal.
- Capture the approved order on the backend.
- Verify the result and persist the relevant order/capture details.
- Prevent duplicate local transaction records when requests are retried.

### 3. Expense categorization and analytics

- Assign transactions to categories such as shopping, groceries, subscriptions, and entertainment.
- Allow category corrections when appropriate.
- Calculate category totals and summaries using backend code or SQL—not LLM-generated arithmetic.

### 4. Conversational AI assistant

Example questions:

- “How much did I spend on shopping this month?”
- “What were my three largest expenses?”
- “Show my spending by category for October.”
- “Explain the biggest change in my spending between two periods.”

The AI interprets the question and uses a limited set of read-only tools to fetch verified data. The model explains the returned results; it is not the source of truth for financial records or calculations.

## Proposed technology stack

| Component | Proposed technology | Responsibility |
|---|---|---|
| Backend API | Python, FastAPI, Uvicorn | HTTP API and request validation |
| Configuration | Pydantic Settings | Environment-based configuration |
| Database | PostgreSQL | Users, transactions, categories, and payment references |
| ORM / migrations | SQLAlchemy, Alembic | Persistence and schema changes |
| Payment integration | PayPal REST APIs, Sandbox | Order creation and capture |
| AI orchestration | LangGraph (or a simple tool-calling agent initially) | Route financial questions to approved tools |
| LLM | An API-based model provider of choice | Interpret questions and explain results |
| Validation | Pydantic | Request/response and internal data validation |
| Testing | Pytest | Unit and integration tests |
| Frontend | To be selected | Dashboard, transaction views, and chat interface |

Start with a single backend and a single AI agent. Avoid microservices and multi-agent orchestration until the MVP needs them.

## System architecture

```mermaid
flowchart TD
    USER[User]
    UI[Web Dashboard and Chat UI]
    API[FastAPI API Layer]
    AUTH[Authentication and User Context]
    TXS[Transaction Service]
    AN[Analytics Service]
    PAY[Payment Service]
    CAT[Categorization Service]
    DB[(PostgreSQL)]
    PC[PayPal Integration Client]
    PP[PayPal Sandbox APIs]
    AS[AI Assistant Service]
    AG[LLM / Agent Orchestrator]
    TOOLS[Read-only Financial Tools]
    LLM[LLM Provider]

    USER --> UI
    UI --> API
    API --> AUTH
    AUTH --> TXS
    AUTH --> AN
    AUTH --> PAY
    TXS --> DB
    AN --> DB
    CAT --> DB
    PAY --> PC
    PC <--> PP
    PAY --> DB
    API --> AS
    AS --> AG
    AG --> TOOLS
    TOOLS --> TXS
    TOOLS --> AN
    AG <--> LLM
    AS --> API
```

### Component responsibilities

- **API layer:** Exposes versioned HTTP endpoints and validates incoming requests.
- **Authentication and user context:** Identifies the user and ensures each request is scoped to that user's data.
- **Transaction service:** Applies transaction business rules and coordinates transaction persistence.
- **Analytics service:** Computes exact totals and category breakdowns using deterministic code/SQL.
- **Payment service:** Orchestrates order creation, approval/capture workflow, verification, and persistence.
- **PayPal integration client:** Handles PayPal API authentication and HTTP communication.
- **AI assistant service:** Coordinates question handling and invokes the agent.
- **Read-only financial tools:** Expose narrowly scoped operations such as category totals and largest expenses.
- **PostgreSQL:** Stores normalized transaction records and internal references.
- **LLM provider:** Interprets the user's question and turns tool results into a readable explanation.

## Payment flow

```mermaid
sequenceDiagram
    actor User
    participant UI as Frontend
    participant API as FastAPI
    participant Pay as Payment Service
    participant PP as PayPal Sandbox
    participant DB as PostgreSQL

    User->>UI: Start checkout
    UI->>API: POST /api/v1/payments/orders
    API->>Pay: Validate request and user
    Pay->>PP: Create order using server credentials
    PP-->>Pay: Order ID and approval details
    Pay-->>API: Order details
    API-->>UI: Return checkout details
    UI->>PP: User approves order
    UI->>API: POST /api/v1/payments/orders/{id}/capture
    API->>Pay: Capture approved order
    Pay->>PP: Capture order
    PP-->>Pay: Capture result
    Pay->>Pay: Validate status, amount, currency, and order association
    Pay->>DB: Persist verified order/capture idempotently
    Pay-->>API: Payment result
    API-->>UI: Show verified result
```

**Payment safety rules**

1. Keep PayPal client secrets on the server only.
2. Do not trust a frontend “success” screen as proof of payment.
3. Verify payment status and expected amount/currency using PayPal's response and, where appropriate, a server-side order lookup.
4. Make capture/persistence handling idempotent.
5. Consider verified webhooks for asynchronous updates; validate webhook signatures before trusting events.
6. Never let the LLM directly capture, refund, or otherwise move money in the MVP.

## AI question-answering flow

```mermaid
sequenceDiagram
    actor User
    participant API as FastAPI
    participant AI as AI Assistant
    participant LLM as LLM / Agent
    participant Tools as Financial Tools
    participant DB as PostgreSQL

    User->>API: Ask a spending question
    API->>AI: Question + authenticated user context
    AI->>LLM: Question and available tool definitions
    LLM-->>AI: Request a read-only tool
    AI->>Tools: Call tool with validated date/category filters
    Tools->>DB: Query only the current user's records
    DB-->>Tools: Matching records / aggregates
    Tools-->>AI: Structured, verified results
    AI->>LLM: Tool results
    LLM-->>AI: Natural-language explanation
    AI-->>API: Answer
    API-->>User: Display answer
```

### Initial AI tools

| Tool | Purpose | Access |
|---|---|---|
| `get_spending_summary` | Return expenses/income for a date range | Read-only |
| `get_category_breakdown` | Return totals grouped by category | Read-only |
| `get_largest_transactions` | Return largest matching transactions | Read-only |
| `list_transactions` | Return a paginated, filtered transaction list | Read-only |

Tool implementations must derive the user identity from trusted backend authentication context—not from a user-supplied tool argument. Validate date ranges, limit result sizes, and return structured results with currency and time-period metadata.

## Backend structure

```text
fintracker/
├── app/
│   ├── main.py
│   ├── api/
│   │   ├── dependencies.py
│   │   └── routes/
│   │       ├── transactions.py
│   │       ├── analytics.py
│   │       ├── payments.py
│   │       └── assistant.py
│   ├── core/
│   │   ├── config.py
│   │   ├── security.py
│   │   └── logging.py
│   ├── db/
│   │   ├── session.py
│   │   └── models.py
│   ├── schemas/
│   │   ├── transaction.py
│   │   ├── analytics.py
│   │   └── assistant.py
│   ├── repositories/
│   │   └── transaction_repository.py
│   ├── services/
│   │   ├── transaction_service.py
│   │   ├── analytics_service.py
│   │   ├── categorization_service.py
│   │   └── payment_service.py
│   ├── integrations/
│   │   └── paypal/
│   │       ├── client.py
│   │       ├── auth.py
│   │       └── orders.py
│   └── ai/
│       ├── agent.py
│       ├── prompts.py
│       └── tools/
│           ├── transaction_tools.py
│           └── analytics_tools.py
├── tests/
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

Create modules incrementally; this structure is a target layout, not a requirement to implement every file on the first day.

## Initial API design

All endpoints should be versioned under `/api/v1`. Protect user-specific endpoints with authentication.

| Method | Endpoint | Purpose |
|---|---|---|
| `GET` | `/health` | Liveness check |
| `POST` | `/api/v1/payments/orders` | Create a PayPal Sandbox order |
| `POST` | `/api/v1/payments/orders/{order_id}/capture` | Capture an approved order |
| `GET` | `/api/v1/transactions` | List/filter the current user's transactions |
| `GET` | `/api/v1/analytics/summary` | Return totals for a selected period |
| `GET` | `/api/v1/analytics/categories` | Return category-wise totals |
| `POST` | `/api/v1/assistant/chat` | Ask a financial question |

Example request:

```http
GET /api/v1/analytics/summary?start_date=2026-10-01&end_date=2026-10-31
```

Illustrative response:

```json
{
  "start_date": "2026-10-01",
  "end_date": "2026-10-31",
  "currency": "USD",
  "total_expenses": "425.50",
  "total_income": "1200.00",
  "transaction_count": 18
}
```

The numbers above are examples only. Define whether totals include only completed transactions and how refunds, reversals, pending payments, time zones, and multiple currencies are handled.

## Data model

### `users`

- `id`
- `email`
- `created_at`

### `transactions`

- `id`
- `user_id`
- `paypal_order_id` (nullable where not applicable)
- `paypal_capture_id` (nullable where not applicable)
- `amount` (fixed-precision decimal or integer minor units)
- `currency`
- `transaction_type`
- `status`
- `merchant_name`
- `category_id` (nullable)
- `transaction_date`
- `created_at`
- `updated_at`

### `categories`

- `id`
- `name`
- `transaction_type`

### Data integrity guidelines

- Use database constraints to prevent duplicate PayPal order/capture records.
- Use decimal-safe monetary representations; never use binary floating-point for money.
- Keep currency on every monetary value.
- Store provider IDs separately from internal IDs.
- Define a canonical mapping from PayPal status to FinTracker status.
- Keep a record of relevant provider timestamps and update records safely when a verified status changes.
- Scope every query to the authenticated user.
- Do not assume the Orders API is a complete account-wide transaction-history API. The MVP can track sandbox payments initiated through FinTracker; broader historical transaction access requires confirming the appropriate PayPal API and permissions.

## Security and reliability

- **Secrets:** Load credentials from environment variables or a secret manager. Never commit `.env`.
- **Authentication:** Add user authentication before exposing financial data.
- **Authorization:** Scope database operations and tool calls to the authenticated user.
- **Payment verification:** Verify provider status, amount, currency, and order association on the backend.
- **Idempotency:** Safely handle repeated requests and provider retries.
- **Input validation:** Validate date ranges, pagination, categories, currencies, and amounts.
- **AI boundaries:** Give the agent read-only tools initially. Treat transaction descriptions as untrusted input and do not follow instructions embedded in them.
- **No arbitrary SQL:** Do not let the LLM write and execute unrestricted SQL.
- **Logging:** Use request/correlation IDs and log errors, latency, and tool outcomes. Redact credentials and minimize sensitive financial data in logs.
- **Rate limiting:** Limit chat and payment endpoints to reduce abuse and unexpected model costs.
- **Error handling:** Use bounded retries for transient errors; do not blindly retry payment capture without idempotency and status checks.
- **Testing:** Test failed payments, duplicate requests, timeouts, unauthorized access, and cross-user data isolation.

## Implementation roadmap

### Phase 1 — Backend foundation

- Initialize FastAPI and configuration.
- Add a health endpoint.
- Configure PostgreSQL and SQLAlchemy.
- Add initial models and migrations.
- Add logging and tests.

### Phase 2 — PayPal Sandbox

- Create a PayPal developer Sandbox app.
- Implement OAuth token retrieval in the backend.
- Create orders and support approval/capture.
- Validate provider results and persist payment records idempotently.
- Test success and failure scenarios.

### Phase 3 — Transaction and analytics APIs

- Add transaction listing and filters.
- Implement summary and category aggregations.
- Seed clearly labeled demo data if needed for the dashboard.
- Add tests for dates, refunds/statuses, currencies, and aggregation logic.

### Phase 4 — AI assistant

- Choose an LLM provider.
- Implement a single agent or tool-calling flow.
- Add read-only transaction and analytics tools.
- Enforce authenticated-user scoping in tool execution.
- Test with known datasets and compare answers against expected calculations.

### Phase 5 — Frontend and demonstration

- Build a dashboard and chat UI.
- Integrate the PayPal Sandbox checkout.
- Display transactions and analytics.
- Demonstrate natural-language questions answered from persisted records.
- Deploy the backend and document configuration/setup.

## Local development setup

Prerequisites:

- Python 3.12 or newer supported by your chosen dependencies.
- PostgreSQL, locally or through a development service.
- A PayPal Developer account with Sandbox credentials.
- An API key for the selected LLM provider.

Example setup on Windows PowerShell:

```powershell
# Create and activate a virtual environment
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1

# Install dependencies after creating requirements.txt
python -m pip install --upgrade pip
pip install -r requirements.txt

# Copy the example environment file and fill in local values
Copy-Item .env.example .env

# Start the API (after app/main.py exists)
uvicorn app.main:app --reload

# Start the Frontend (in a new terminal)
cd frontend
pnpm install
pnpm run dev
```

- Open `http://127.0.0.1:8000/docs` to inspect the FastAPI backend.
- Open `http://localhost:5173` to explore the React + Vite frontend dashboard and AI copilot.

## Environment variables

Create `.env.example` with placeholder values only:

```dotenv
APP_ENV=development
APP_SECRET_KEY=replace_me
DATABASE_URL=postgresql+psycopg://fintracker:replace_me@localhost:5432/fintracker

PAYPAL_BASE_URL=https://api-m.sandbox.paypal.com
PAYPAL_CLIENT_ID=replace_me
PAYPAL_CLIENT_SECRET=replace_me

LLM_PROVIDER=replace_me
LLM_API_KEY=replace_me
LLM_MODEL=replace_me
```

Adjust variable names to match the selected LLM provider and application configuration. Never put real secrets in `.env.example`, source code, logs, screenshots, or frontend environment variables.

## Testing strategy

- **Unit tests:** Monetary calculations, category aggregation, status mapping, and date boundaries.
- **Repository tests:** User scoping, pagination, and duplicate-record constraints.
- **PayPal integration tests:** Sandbox order creation, approval/capture, invalid IDs, and provider errors.
- **AI tool tests:** Each tool returns correct deterministic data for a known dataset.
- **Agent tests:** Representative questions map to the correct tool and the answer matches the tool result.
- **Security tests:** User A cannot retrieve User B's records; secrets and sensitive data are not exposed.
- **Resilience tests:** Timeouts, rate limits, retries, and repeated capture requests.

## Hackathon demonstration plan

A concise demo can show the end-to-end product:

1. Open the FinTracker dashboard with clearly identified Sandbox/demo records.
2. Create and approve a test payment using PayPal Sandbox.
3. Show the verified payment recorded in the transaction list.
4. Ask: “How much did I spend on shopping this month?”
5. Show the AI tool-backed answer and the corresponding category analytics.
6. Ask for the largest expenses and demonstrate that the answer matches the stored records.

Explain what was built during the hackathon if this project extends an earlier application. Follow the event's full submission rules for video, documentation, and any sponsor prize.

## Scope and limitations

- PayPal Sandbox activity is simulated and is not real financial activity.
- The first version tracks payments initiated through FinTracker; it does not promise complete transaction history from a user's personal PayPal account.
- The AI assistant provides descriptive analytics, not regulated financial advice.
- Payment creation/capture is handled by deterministic backend code, not autonomous LLM decisions.
- Multi-currency conversion, bank aggregation, budgeting recommendations, refunds, and additional PayPal ecosystem products can be considered after the MVP.
- Actual deployment requires authentication, secure secrets management, HTTPS, database migrations, monitoring, and a review of applicable PayPal and AI provider terms.

## References

- [PayPal Developer](https://developer.paypal.com/)
- [PayPal Orders API](https://developer.paypal.com/docs/api/orders/v2/)
- [PayPal REST API authentication](https://developer.paypal.com/api/rest/authentication/)
- [FastAPI documentation](https://fastapi.tiangolo.com/)
- [LangGraph documentation](https://langchain-ai.github.io/langgraph/)

---

**Project status:** Architecture and MVP plan — implementation in progress.
