from datetime import date
from typing import Optional
from sqlalchemy.orm import Session
from app.ai.tools.transaction_tools import TransactionTools
from app.ai.tools.analytics_tools import AnalyticsTools
from app.ai.tools.budget_tools import BudgetTools
from app.ai.tools.goal_tools import GoalTools
from app.ai.tools.forecast_tools import ForecastTools
from app.schemas.assistant import AssistantChatResponse
from app.core.config import settings
from app.core.logging import logger


class AIAssistantAgent:
    """
    Financial AI Assistant that delegates all financial math to read-only backend tools.
    Never computes numbers inside the LLM prompt. Quotes tool values verbatim.
    """

    def __init__(self, db: Session, user_id: str):
        self.db = db
        self.user_id = user_id

    async def answer_question(
        self,
        question: str,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
    ) -> AssistantChatResponse:
        q_lower = question.lower()

        # 1. Budget status
        if any(w in q_lower for w in ("budget", "blow my budget", "over budget", "budget health")):
            tool_name = "get_budget_status"
            data = BudgetTools.get_budget_status(self.db, user_id=self.user_id)
            explanation = self._format_budget_explanation(data)

        # 2. Goal progress
        elif any(w in q_lower for w in ("goal progress", "track for my", "savings goal", "on track")):
            tool_name = "get_goal_progress"
            data = GoalTools.get_goal_progress(self.db, user_id=self.user_id)
            explanation = self._format_goal_progress_explanation(data)

        # 3. List goals
        elif any(w in q_lower for w in ("what goals", "my goals", "list goals", "show goals")):
            tool_name = "list_goals"
            data = GoalTools.list_goals(self.db, user_id=self.user_id)
            explanation = self._format_list_goals_explanation(data)

        # 4. Month-end forecast
        elif any(w in q_lower for w in ("forecast", "save this month", "month end", "projected")):
            tool_name = "get_month_end_forecast"
            data = ForecastTools.get_month_end_forecast(self.db, user_id=self.user_id)
            explanation = self._format_forecast_explanation(data)

        # 5. Upcoming bills
        elif any(w in q_lower for w in ("upcoming", "bills", "what's due", "due in", "subscriptions due")):
            tool_name = "get_upcoming_bills"
            data = ForecastTools.get_upcoming_bills(self.db, user_id=self.user_id, days=14)
            explanation = self._format_upcoming_explanation(data)

        # 6. Period comparison
        elif any(w in q_lower for w in ("compare", "rise vs", "increase vs", "vs last month", "why did spending")):
            tool_name = "compare_periods"
            data = AnalyticsTools.compare_periods(self.db, user_id=self.user_id)
            explanation = self._format_compare_explanation(data)

        # 7. Category breakdown
        elif any(w in q_lower for w in ("category", "categories", "breakdown", "shopping", "groceries", "spend on")):
            tool_name = "get_category_breakdown"
            data = AnalyticsTools.get_category_breakdown(
                self.db, user_id=self.user_id, start_date=start_date, end_date=end_date
            )
            explanation = self._format_category_explanation(data)

        # 8. Largest transactions
        elif any(w in q_lower for w in ("largest", "biggest", "highest", "most expensive")):
            tool_name = "get_largest_transactions"
            data = TransactionTools.get_largest_transactions(
                self.db, user_id=self.user_id, limit=5, start_date=start_date, end_date=end_date
            )
            explanation = self._format_largest_explanation(data)

        # 9. List transactions
        elif any(w in q_lower for w in ("recent", "list", "show my transactions", "history", "orders", "swiggy")):
            tool_name = "list_transactions"
            data = TransactionTools.list_transactions(self.db, user_id=self.user_id, limit=10)
            explanation = self._format_list_explanation(data)

        # 10. Spending summary (Default)
        else:
            tool_name = "get_spending_summary"
            data = AnalyticsTools.get_spending_summary(
                self.db, user_id=self.user_id, start_date=start_date, end_date=end_date
            )
            explanation = self._format_summary_explanation(data)

        return AssistantChatResponse(
            answer=explanation,
            tool_used=tool_name,
            verified_data=data,
        )

    def _format_summary_explanation(self, data: dict) -> str:
        count = data.get("transaction_count", 0)
        curr = data.get("currency", "INR")
        expenses = data.get("total_expenses", "0.00")
        income = data.get("total_income", "0.00")
        savings_rate = data.get("savings_rate")
        sr_text = f"{savings_rate}%" if savings_rate is not None else "N/A"
        return (
            f"Here is your spending summary:\n\n"
            f"- **Total Expenses:** {curr} {expenses}\n"
            f"- **Total Income:** {curr} {income}\n"
            f"- **Net Savings:** {curr} {data.get('net_savings', '0.00')}\n"
            f"- **Savings Rate:** {sr_text}\n"
            f"- **Total Transactions:** {count}"
        )

    def _format_category_explanation(self, data: dict) -> str:
        categories = data.get("categories", [])
        curr = data.get("currency", "INR")
        total = data.get("total_expenses", "0.00")
        if not categories:
            return f"You have recorded {curr} 0.00 in expenses for this period."

        lines = [f"Your total spending of **{curr} {total}** is broken down by category:"]
        for cat in categories:
            lines.append(f"- **{cat['category_name']}:** {curr} {cat['total_amount']} ({cat['percentage']}%)")
        return "\n".join(lines)

    def _format_largest_explanation(self, data: dict) -> str:
        txs = data.get("transactions", [])
        if not txs:
            return "No matching expense transactions found."

        lines = ["Here are your largest recorded expenses:"]
        for i, tx in enumerate(txs, 1):
            lines.append(
                f"{i}. **{tx['currency']} {tx['amount']}** at {tx['merchant'] or 'Unknown'} "
                f"({tx['category']}) on {str(tx.get('date'))[:10]}"
            )
        return "\n".join(lines)

    def _format_list_explanation(self, data: dict) -> str:
        items = data.get("items", [])
        if not items:
            return "No transactions found."

        lines = [f"Found {data.get('total_count', 0)} transactions (showing latest {len(items)}):"]
        for tx in items:
            lines.append(
                f"- **{tx['currency']} {tx['amount']}** ({tx['type'].upper()}): "
                f"{tx['merchant'] or 'N/A'} - {tx['category']} on {str(tx.get('date'))[:10]}"
            )
        return "\n".join(lines)

    def _format_budget_explanation(self, data: dict) -> str:
        curr = data.get("currency", "INR")
        items = data.get("items", [])
        if not items:
            return f"No budget items are configured for this month. Total unbudgeted spend is {curr} {data.get('unbudgeted_spent', '0.00')}."

        lines = [
            f"**Budget Health Status ({data.get('period', {}).get('start')} to {data.get('period', {}).get('end')}):**\n",
            f"- **Total Budgeted:** {curr} {data.get('total_budgeted')}",
            f"- **Total Spent:** {curr} {data.get('total_spent')}",
            f"- **Unbudgeted Spend:** {curr} {data.get('unbudgeted_spent')}\n",
            "Category breakdown:",
        ]
        for it in items:
            status_emoji = "⚠️" if it["status"] == "warning" else ("🚨" if it["status"] == "over" else "✅")
            lines.append(
                f"- {status_emoji} **{it['category']}:** spent {curr} {it['spent']} / {curr} {it['budgeted']} "
                f"({it['percent_used']}%) — status is `{it['status']}`, projected spend {curr} {it['projected_spend']}"
            )
        return "\n".join(lines)

    def _format_goal_progress_explanation(self, data: dict) -> str:
        if "active_goals" in data:
            goals = data["active_goals"]
            if not goals:
                return "You currently have no active goals."
            lines = ["Here is the progress on your active goals:"]
            for g in goals:
                lines.append(
                    f"- **{g['title']}** ({g['goal_type']}): {g['currency']} {g['current']} / {g['currency']} {g['target']} "
                    f"({g['percent']}%) — status `{g['progress_status']}`, projected: {g['currency']} {g['projected_end_value']}"
                )
            return "\n".join(lines)
        else:
            return (
                f"Goal **{data['title']}** ({data['goal_type']}):\n"
                f"- **Current Progress:** {data['currency']} {data['current']} / {data['currency']} {data['target']} ({data['percent']}%)\n"
                f"- **Projected End Value:** {data['currency']} {data['projected_end_value']}\n"
                f"- **Status:** `{data['progress_status']}`\n"
                f"- **Days Remaining:** {data['days_remaining']}"
            )

    def _format_list_goals_explanation(self, data: dict) -> str:
        goals = data.get("goals", [])
        if not goals:
            return "You have no recorded financial goals."
        lines = [f"You have {len(goals)} goals:"]
        for g in goals:
            lines.append(
                f"- **{g['title']}** ({g['goal_type']}, {g['period_type']}): Target {g['target_amount']} — status: `{g['status']}`"
            )
        return "\n".join(lines)

    def _format_forecast_explanation(self, data: dict) -> str:
        curr = data.get("currency", "INR")
        return (
            f"**Month-End Forecast ({data.get('month')}):**\n\n"
            f"- **Projected Income:** {curr} {data.get('projected_income')}\n"
            f"- **Projected Expenses:** {curr} {data.get('projected_expense')}\n"
            f"- **Projected Net Savings:** {curr} {data.get('projected_net_savings')}\n\n"
            f"Assumptions:\n"
            f"- Actual expenses to date: {curr} {data.get('actual_expense_to_date')}\n"
            f"- Expected recurring bills still due: {curr} {data.get('recurring_expense_due')}\n"
            f"- Daily variable run rate: {curr} {data.get('variable_daily_rate')}/day"
        )

    def _format_upcoming_explanation(self, data: dict) -> str:
        items = data.get("items", [])
        days = data.get("days", 14)
        if not items:
            return f"No recurring bills or income are scheduled for the next {days} days."
        lines = [f"Upcoming scheduled recurring items for the next {days} days:"]
        for it in items:
            lines.append(
                f"- **{it['due_date']}**: {it['title']} ({it['transaction_type']}) — {it['amount']} ({it.get('category_name') or 'N/A'})"
            )
        return "\n".join(lines)

    def _format_compare_explanation(self, data: dict) -> str:
        curr = data.get("currency", "INR")
        return (
            f"**Period Comparison ({data.get('comparison_type')}):**\n\n"
            f"- **Income Delta:** {curr} {data.get('income_delta')}\n"
            f"- **Expense Delta:** {curr} {data.get('expense_delta')}\n"
            f"- **Net Savings Delta:** {curr} {data.get('net_delta')}\n\n"
            f"Category changes have been calculated and verified from database transactions."
        )
