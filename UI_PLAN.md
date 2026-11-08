# FinTracker — Frontend UI Architecture & Implementation Plan

> **Design Aesthetic:** Minimalistic Modern Finance  
> **Tech Stack:** React (v18+) with Vite, TypeScript, Tailwind CSS, Lucide Icons, Recharts  
> **Backend Integration:** FastAPI REST API (`/api/v1`) with PayPal Sandbox & Deterministic AI Assistant  

---
  
## 1. Design System & Color Palette

The interface adopts a **clean, distraction-free, data-first financial aesthetic**. It prioritizes high readability, subtle elevations, generous whitespace, and sharp tabular typography for currency figures.

### 1.1 Color Tokens & Semantic Usage

| Token Name | Hex Code | Tailwind Class / CSS Variable | Semantic Usage |
|---|---|---|---|
| **Primary** | `#2563EB` | `bg-brand-primary` / `#2563EB` | Primary CTA buttons, active sidebar links, brand badges, key focus borders |
| **Secondary** | `#0F766E` | `bg-brand-secondary` / `#0F766E` | Analytical headers, secondary badges, subtle tags, auxiliary metrics |
| **Accent** | `#14B8A6` | `bg-brand-accent` / `#14B8A6` | Chart progress bars, active highlights, AI response indicators, hover states |
| **Background** | `#F8FAFC` | `bg-brand-bg` / `#F8FAFC` | Application canvas / page background (Slate-50) |
| **Card / Surface** | `#FFFFFF` | `bg-brand-card` / `#FFFFFF` | Cards, modals, drawers, input backgrounds, dropdown menus |
| **Text Primary** | `#0F172A` | `text-brand-text` / `#0F172A` | Headings, primary body text, monetary amounts (Slate-900) |
| **Positive** | `#16A34A` | `text-brand-positive` / `#16A34A` | Income transactions, positive net balance, successful PayPal captures |
| **Negative** | `#DC2626` | `text-brand-negative` / `#DC2626` | Expenses, refund alerts, over-budget warnings, error states |

### 1.2 Neutral & Supporting Tokens

- **Border / Divider:** `#E2E8F0` (Slate-200) — delicate 1px boundaries, no heavy shadows.
- **Muted Text:** `#64748B` (Slate-500) — timestamps, metadata labels, helper text.
- **Hover Background:** `#F1F5F9` (Slate-100) — table row hover, navigation item hover.
- **Glass / Overlay:** `rgba(15, 23, 42, 0.4)` — modal backdrop with `backdrop-blur-sm`.

### 1.3 Typography & Micro-Interactions

- **Font Family:** `Inter`, system `-apple-system`, BlinkMacSystemFont, "Segoe UI", Roboto.
- **Tabular Figures:** Numbers formatted with `font-mono` or `tabular-nums` so financial columns align vertically without shifting.
- **Corners & Elevation:** `rounded-xl` (12px) for cards, `rounded-lg` (8px) for buttons/inputs. Ultra-soft shadows (`shadow-sm` / `shadow-[0_1px_3px_rgba(0,0,0,0.04)]`).
- **Transitions:** `transition-all duration-150 ease-in-out` for snappy, native-app-like responsiveness.

---

## 2. Information Architecture & Navigation

The application uses an **App Shell** architecture featuring a fixed collapsible sidebar, a top status bar, and a main content viewport.

```
+-----------------------------------------------------------------------------------------+
|                                    APP HEADER BAR                                       |
|  [Logo] FinTracker    |   Date Range: [This Month v]   |   User: [demo-user-1 v]  [+ Pay] |
+---------------+-------------------------------------------------------------------------+
|  SIDEBAR      |  MAIN CONTENT VIEWPORT                                                  |
|               |                                                                         |
|  [D] Dashboard|  +---------------+ +---------------+ +---------------+ +---------------+  |
|  [T] Trxs     |  | Total Income  | | Total Expense | | Net Balance   | | Trx Count     |  |
|  [A] Analytics|  | $4,850.00     | | $1,280.40     | | +$3,569.60    | | 18            |  |
|  [C] AI Chat  |  +---------------+ +---------------+ +---------------+ +---------------+  |
|  [P] Checkout |                                                                         |
|               |  +--------------------------------+ +--------------------------------+  |
|  [Settings]   |  | Category Spending (Donut Chart)| | Recent Transactions (Table)    |  |
|               |  +--------------------------------+ +--------------------------------+  |
|  [v0.1.0]     |                                                                         |
+---------------+-------------------------------------------------------------------------+
```

### 2.1 Route Map

| Route | View Name | Key Functionality |
|---|---|---|
| `/` | **Dashboard** | High-level financial pulse: KPI summary cards, spending donut chart, recent transactions, quick AI prompt launcher |
| `/transactions` | **Transactions Hub** | Full transactional ledger with multi-attribute filtering (date range, category, income/expense, status), pagination, and manual transaction entry modal |
| `/analytics` | **Spending Analytics** | Category-by-category breakdown table with visual distribution bars, top 5/10 largest purchases leaderboard, monthly comparison |
| `/assistant` | **AI Assistant** | Full-page conversational copilot with query chips, question-answering, and verified deterministic data inspectors |
| `/checkout` | **PayPal Sandbox Pay** | Interactive payment checkout simulator: create PayPal order, redirect/approve in PayPal sandbox, idempotent capture, and instant receipt generation |

---

## 3. Screen-by-Screen UI Specifications

### 3.1 Executive Dashboard (`/`)

The entry point provides an instant, glanceable summary of financial health for the selected period.

1. **Header KPI Cards (4-column grid):**
   - **Total Income:** Large bold amount in `#0F172A`, positive trend pill in `#16A34A` background tint (`#DCFCE7`), `ArrowUpRight` icon.
   - **Total Expenses:** Large bold amount, negative indicator in `#DC2626` background tint (`#FEE2E2`), `ArrowDownRight` icon.
   - **Net Cashflow / Balance:** Computed difference (`Income - Expenses`), styled green if positive, red if negative.
   - **Transaction Count:** Total recorded events in the selected timeframe, with average ticket size calculation.

2. **Visual Analytics Grid (2-column layout):**
   - **Left Card — Category Distribution:**
     - Donut chart rendered via Recharts using palette colors (`#2563EB`, `#0F766E`, `#14B8A6`, `#3B82F6`, `#0D9488`).
     - Center text displays total expenses.
     - Interactive legend with category name, amount, and percentage of total.
   - **Right Card — Recent Transactions:**
     - Clean minimalist table showing last 5-7 transactions.
     - Category pills with subtle background tints.
     - Formatted currency with `+` / `-` indicators.
     - Direct link: *"View all transactions →"*.

3. **Quick AI Prompt Bar:**
   - Docked at the bottom or top of the dashboard.
   - Suggestion chips:
     - *"What were my 3 biggest expenses?"*
     - *"How much did I spend on Groceries?"*
     - *"Show summary for this month"*
   - Clicking a chip opens the AI assistant drawer or navigates directly with prefilled query.

---

### 3.2 Transactions Hub (`/transactions`)

A power-user ledger designed for auditing and managing transaction data.

1. **Filter & Action Toolbar:**
   - **Date Range Picker:** Presets (*All Time, Last 7 Days, This Month, Last Month, Custom*).
   - **Type Toggle:** Segmented pill control: `[All | Expenses | Income]`.
   - **Category Filter:** Dropdown populated dynamically via `GET /api/v1/transactions/categories`.
   - **Currency Filter:** USD, EUR, GBP dropdown (defaults to USD).
   - **Search Bar:** Real-time filter by merchant name or notes.
   - **Action Button:** `+ Add Transaction` (Primary `#2563EB` button).

2. **Ledger Table:**
   - Columns: `Date`, `Merchant`, `Category`, `Type`, `Payment Method / PayPal ID`, `Status`, `Amount`.
   - Minimalist zebra or crisp border divider lines (`border-b border-slate-100`).
   - PayPal orders feature a clickable badge showing `Order ID` and `Capture ID` in a popover.
   - Status badges:
     - `COMPLETED`: Soft green badge (`text-emerald-700 bg-emerald-50`).
     - `PENDING`: Soft amber badge.
     - `FAILED`: Soft red badge.

3. **Pagination & Page Size:**
   - Clean pagination controls (`Showing 1 to 50 of 120 results`, `Previous` / `Next`).

4. **"Add Transaction" Modal:**
   - Slide-over or centered modal dialog.
   - Fields: Amount, Currency, Transaction Type (Expense/Income), Category select, Merchant Name, Date picker.
   - Submits to `POST /api/v1/transactions`.

---

### 3.3 Spending Analytics (`/analytics`)

Dedicated space for understanding spending behaviors and identifying outliers.

1. **Period Selector & Summary Ribbon:**
   - Start Date & End Date pickers with quick comparison toggles.
   - Shows computed totals from `GET /api/v1/analytics/summary`.

2. **Category Spending Breakdown:**
   - Detailed progress bars showing each category's contribution to total spending:
     - Category name & icon
     - Total amount spent (`$XXX.XX`)
     - Number of transactions
     - Percentage of total expenses (e.g., `42.5%`) with an animated fill bar in `#14B8A6`.

3. **Largest Purchases Leaderboard:**
   - Backed by `GET /api/v1/analytics/largest?limit=5`.
   - Ranked cards (#1 to #5) highlighting high-value outliers.
   - Displays merchant name, category, transaction date, and large emphasized amount.

---

### 3.4 AI Financial Assistant (`/assistant`)

A conversational financial copilot strictly grounded in backend deterministic calculations.

1. **Chat Stream Interface:**
   - User messages: Minimalist dark pill (`bg-[#0F172A] text-white self-end`).
   - Assistant messages: Crisp white card (`bg-white border border-slate-200 text-[#0F172A] self-start`).
   - Streaming/typing indicator with teal pulsating dots (`#14B8A6`).

2. **Verified Backend Data Inspector:**
   - Below each assistant response, an expandable "Verified Calculation" accordion displays:
     - **Tool Invoked:** e.g., `tool_used: get_category_breakdown` or `get_spending_summary`.
     - **Deterministic Database Output:** Clean JSON or table view of the exact SQL-verified numbers, reinforcing zero hallucination.

3. **Suggested Query Pills:**
   - Quick-start queries:
     - 💳 *"How much did I spend on Shopping this month?"*
     - 🔍 *"What were my top 5 largest expenses?"*
     - 📊 *"Show my category breakdown"*
     - 💰 *"What is my total net income vs expense?"*

---

### 3.5 PayPal Sandbox Checkout & Simulator (`/checkout`)

A live interactive sandbox demonstration screen showcasing FinTracker's core PayPal integration.

1. **Order Creation Form:**
   - Amount input (numeric with `$` prefix).
   - Currency selector (USD default).
   - Merchant Name (e.g., *"Apple Store"*, *"Best Buy Sandbox"*, *"GitHub Subscription"*).
   - Category selector (Shopping, Subscriptions, Utilities).
   - Description note.
   - **Action:** Primary button *"Create PayPal Order"*.

2. **PayPal Checkout Simulation Flow:**
   - Calls `POST /api/v1/payments/orders`.
   - Displays PayPal Order Details:
     - `order_id` (e.g. `5XX12345YY67890`)
     - Status: `CREATED`
     - Action button: *"Authorize in PayPal Sandbox"* (opens `approval_url` in modal or pop-up window).
   - **Capture Step:**
     - User clicks *"Capture & Record Payment"*.
     - Calls `POST /api/v1/payments/orders/{order_id}/capture`.
     - Backend verifies capture, records transaction, and prevents duplicates.
   - **Payment Receipt Card:**
     - Displays formatted success receipt with PayPal Capture ID, Transaction ID, and direct link to view it in the Transactions ledger.

---

## 4. Frontend Technology Stack & Directory Structure

### 4.1 Technology Stack

| Layer | Library / Tool | Justification |
|---|---|---|
| **Build Tool & Bundler** | Vite 5+ | Instant hot-module-replacement (HMR), fast TypeScript compilation |
| **Framework** | React 18+ (TypeScript) | Predictable component lifecycle, robust typing |
| **Styling** | Tailwind CSS + `@tailwindcss/forms` | Rapid utility-first styling adhering strictly to design tokens |
| **Icons** | `lucide-react` | Clean, modern, lightweight outline icon set |
| **Data Fetching / State** | TanStack React Query (v5) + Axios | Server-state caching, automatic background invalidation on mutation |
| **Routing** | React Router v6 | Client-side routing with nested layouts |
| **Charts** | Recharts | Composable SVG-based chart components with custom tooltips |
| **Date Utilities** | `date-fns` | Lightweight date manipulation and formatting |

### 4.2 Proposed Directory Structure

```text
frontend/
├── index.html
├── package.json
├── postcss.config.js
├── tailwind.config.js
├── tsconfig.json
├── vite.config.ts
└── src/
    ├── main.tsx
    ├── App.tsx
    ├── index.css
    ├── types/
    │   ├── transaction.ts       # Mirroring backend TransactionRead, TransactionCreate, etc.
    │   ├── analytics.ts         # SpendingSummary, CategoryBreakdownResponse, etc.
    │   ├── payment.ts           # OrderCreateRequest, OrderCreateResponse, OrderCaptureResponse
    │   └── assistant.ts         # AssistantChatRequest, AssistantChatResponse
    ├── services/
    │   ├── api.ts               # Axios base instance with X-User-Id header & error interceptors
    │   ├── transactionsApi.ts   # listTransactions, createTransaction, listCategories
    │   ├── analyticsApi.ts      # getSpendingSummary, getCategoryBreakdown, getLargestExpenses
    │   ├── paymentsApi.ts       # createPaypalOrder, capturePaypalOrder
    │   └── assistantApi.ts      # chatWithAssistant
    ├── components/
    │   ├── common/
    │   │   ├── Button.tsx       # Primary (#2563EB), Secondary (#0F766E), Outline, Ghost
    │   │   ├── Card.tsx         # White card (#FFFFFF) with border-slate-200 and soft padding
    │   │   ├── Badge.tsx        # Status and category indicator pills
    │   │   ├── Input.tsx        # Minimal text and numeric inputs
    │   │   ├── Select.tsx       # Form select dropdown
    │   │   ├── Modal.tsx        # Accessible backdrop modal dialog
    │   │   └── Skeleton.tsx     # Loading placeholders
    │   ├── layout/
    │   │   ├── AppLayout.tsx    # Shell wrapper with Sidebar and TopBar
    │   │   ├── Sidebar.tsx      # Navigation links with active states
    │   │   └── TopBar.tsx       # Global filters, user context switcher, quick action button
    │   ├── dashboard/
    │   │   ├── StatCard.tsx     # KPI summary card with trend indicator
    │   │   ├── SpendingDonut.tsx# Recharts category pie/donut visualization
    │   │   └── RecentTable.tsx  # Mini ledger for latest entries
    │   ├── transactions/
    │   │   ├── TransactionTable.tsx
    │   │   ├── TransactionFilters.tsx
    │   │   └── AddTransactionModal.tsx
    │   ├── analytics/
    │   │   ├── CategoryProgressList.tsx
    │   │   └── LargestExpensesLeaderboard.tsx
    │   ├── assistant/
    │   │   ├── ChatWindow.tsx
    │   │   ├── MessageBubble.tsx
    │   │   └── VerifiedDataBadge.tsx
    │   └── payments/
    │       ├── PaypalOrderForm.tsx
    │       ├── PaypalSandboxModal.tsx
    │       └── PaymentReceipt.tsx
    └── pages/
        ├── DashboardPage.tsx
        ├── TransactionsPage.tsx
        ├── AnalyticsPage.tsx
        ├── AssistantPage.tsx
        └── CheckoutPage.tsx
```

---

## 5. Tailwind Configuration & Design Tokens

Here is the exact Tailwind configuration mapping to the requested color theme:

```javascript
// tailwind.config.js
/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,ts,jsx,tsx}"],
  theme: {
    extend: {
      colors: {
        brand: {
          primary: "#2563EB",   // Modern Finance Blue
          secondary: "#0F766E", // Deep Teal
          accent: "#14B8A6",    // Vibrant Teal
          bg: "#F8FAFC",        // Slate 50 Canvas
          card: "#FFFFFF",      // Crisp White
          text: "#0F172A",      // Slate 900
          positive: "#16A34A",  // Green
          negative: "#DC2626",  // Red
        },
        slate: {
          border: "#E2E8F0",
          muted: "#64748B",
          hover: "#F1F5F9",
        }
      },
      fontFamily: {
        sans: ["Inter", "system-ui", "sans-serif"],
        mono: ["JetBrains Mono", "Menlo", "monospace"],
      },
      boxShadow: {
        card: "0 1px 3px 0 rgba(0, 0, 0, 0.05), 0 1px 2px 0 rgba(0, 0, 0, 0.03)",
        dropdown: "0 10px 15px -3px rgba(0, 0, 0, 0.08), 0 4px 6px -2px rgba(0, 0, 0, 0.04)",
      }
    },
  },
  plugins: [],
}
```

---

## 6. Implementation Phasing & Next Steps

1. **Phase 1: Project Scaffolding & Theme Setup**
   - Initialize Vite React TypeScript project in `frontend/`.
   - Install dependencies: `lucide-react`, `recharts`, `axios`, `clsx`, `tailwind-merge`, `@tanstack/react-query`.
   - Configure Tailwind with `#2563EB`, `#0F766E`, `#14B8A6`, `#F8FAFC`, `#FFFFFF`, `#0F172A`, `#16A34A`, `#DC2626`.
   - Configure Vite proxy to route `/api` to backend at `http://localhost:8000`.

2. **Phase 2: Core API Layer & App Layout**
   - Implement typed API client (`src/services/api.ts`) supporting `X-User-Id` header.
   - Build responsive `AppLayout` with navigation links, logo, and user switcher.
   - Implement common UI atomic components (`Button`, `Card`, `Badge`, `Input`, `Select`).

3. **Phase 3: Dashboard Implementation**
   - Build `StatCard` displaying Total Income, Total Expenses, Net Balance, and Counts from `/api/v1/analytics/summary`.
   - Implement `SpendingDonut` using Recharts for category distribution from `/api/v1/analytics/categories`.
   - Build `RecentTable` showing last 5 transactions with status pills.

4. **Phase 4: Transactions Hub & Filter Engine**
   - Build complete `TransactionTable` with pagination, sorting, and type indicators.
   - Build `TransactionFilters` for date ranges, category filtering, and transaction type.
   - Implement `AddTransactionModal` with form validation.

5. **Phase 5: Spending Analytics Page**
   - Build `CategoryProgressList` with proportional progress bars.
   - Build `LargestExpensesLeaderboard` highlighting top purchases.

6. **Phase 6: Conversational AI Financial Assistant**
   - Build chat stream interface with suggested prompt pills.
   - Integrate with `/api/v1/assistant/chat`.
   - Implement `VerifiedDataBadge` to inspect backend calculations.

7. **Phase 7: PayPal Sandbox Payment Experience**
   - Build `PaypalOrderForm` to trigger `/api/v1/payments/orders`.
   - Build Sandbox checkout modal with direct PayPal Sandbox redirect/simulator.
   - Implement capture handler calling `/api/v1/payments/orders/{order_id}/capture`.
   - Display confirmation receipt and auto-refresh transactions ledger.

8. **Phase 8: Verification & Polish**
   - Verify all responsive breakpoints (mobile, tablet, desktop).
   - Test end-to-end integration with live backend database and seed data.

