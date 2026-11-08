# FinTracker — Frontend UI & AI Copilot

Modern React + TypeScript dashboard and conversational AI spending copilot for FinTracker, built with Vite, Tailwind CSS, Lucide icons, and Recharts.

---

## Folder Structure

```text
frontend/
├── public/                 # Static assets
├── src/
│   ├── assets/             # Brand logos and iconography
│   ├── components/         # Modular UI components
│   │   ├── analytics/      # Category breakdowns & largest expense cards
│   │   ├── assistant/      # Chat messages and prompt pills
│   │   ├── common/         # Buttons, inputs, badges, modals, cards
│   │   ├── dashboard/      # Donut charts, stat cards, quick prompts
│   │   ├── layout/         # TopBar, Sidebar, AppLayout
│   │   ├── payments/       # PayPal Sandbox checkout card & status flows
│   │   └── transactions/   # Transaction table, filters, modal forms
│   ├── pages/              # Route views
│   │   ├── DashboardPage.tsx
│   │   ├── TransactionsPage.tsx
│   │   ├── AnalyticsPage.tsx
│   │   ├── CheckoutPage.tsx
│   │   └── AssistantPage.tsx
│   ├── services/           # Axios API service integrations
│   │   ├── api.ts          # Central Axios client with dynamic X-User-Id header
│   │   ├── transactionsApi.ts
│   │   ├── analyticsApi.ts
│   │   ├── paymentsApi.ts
│   │   └── assistantApi.ts
│   ├── types/              # TypeScript interfaces and data models
│   │   ├── transaction.ts
│   │   ├── analytics.ts
│   │   ├── payment.ts
│   │   └── assistant.ts
│   ├── App.tsx             # Root router and layout wrapper
│   ├── main.tsx            # React DOM mounting entry point
│   └── index.css           # Tailwind directives and custom theme styles
├── .env.example            # Example frontend environment variables
├── .gitignore              # Node / Vite gitignore
├── index.html              # Single page application HTML shell
├── package.json            # Dependencies and npm/pnpm scripts
├── pnpm-lock.yaml          # Pnpm lockfile
├── postcss.config.js       # PostCSS configuration
├── tailwind.config.js      # Tailwind CSS configuration
├── tsconfig.json           # TypeScript compiler configuration
└── vite.config.ts          # Vite build and API reverse-proxy configuration
```

---

## Prerequisites

- **Node.js**: v20 or newer
- **Package Manager**: [pnpm](https://pnpm.io/) (or npm / yarn)

---

## Getting Started

1. **Navigate to the frontend directory:**
   ```bash
   cd frontend
   ```

2. **Install dependencies:**
   ```bash
   pnpm install
   ```

3. **Configure environment variables (optional):**
   ```bash
   cp .env.example .env
   ```
   *Note: Vite dev proxy is pre-configured in `vite.config.ts` to automatically route `/api` to the backend on `http://127.0.0.1:8000`.*

4. **Start the development server:**
   ```bash
   pnpm dev
   ```
   Open [http://localhost:5173](http://localhost:5173) in your browser.

---

## Available Scripts

- `pnpm dev`: Starts the local Vite development server with Hot Module Replacement (HMR).
- `pnpm build`: Type-checks with `tsc` and compiles production assets into `dist/`.
- `pnpm preview`: Serves the production build locally for verification.

---

## Key Features

- **Executive Financial Dashboard**: Spending donut charts, monthly income vs expense summaries, quick AI prompt actions.
- **Transaction Explorer**: Filterable transaction table with date ranges, categories, and types.
- **PayPal Sandbox Checkout**: Real-time order creation and capture flow, with simulated sandbox fallback.
- **Conversational AI Copilot**: Chat interface backed by deterministic backend analytics tools.
- **User Context Switcher**: Seamlessly switch between active user profiles directly in the top bar.

