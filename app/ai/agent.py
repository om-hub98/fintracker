from datetime import date
from typing import Optional
from sqlalchemy.orm import Session
from app.ai.tools.transaction_tools import TransactionTools
from app.ai.tools.analytics_tools import AnalyticsTools
from app.schemas.assistant import AssistantChatResponse
from app.core.config import settings
from app.core.logging import logger
import httpx


class AIAssistantAgent:
    """
    Financial AI Assistant that delegates calculations to read-only backend tools.
    Ensures calculations are performed deterministically in the database.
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

        # Intent Routing
        if any(w in q_lower for w in ("category", "categories", "breakdown", "shopping", "groceries", "spend on")):
            tool_name = "get_category_breakdown"
            data = AnalyticsTools.get_category_breakdown(
                self.db, user_id=self.user_id, start_date=start_date, end_date=end_date
            )
            explanation = self._format_category_explanation(data)

        elif any(w in q_lower for w in ("largest", "biggest", "highest", "most expensive")):
            tool_name = "get_largest_transactions"
            data = TransactionTools.get_largest_transactions(
                self.db, user_id=self.user_id, limit=5, start_date=start_date, end_date=end_date
            )
            explanation = self._format_largest_explanation(data)

        elif any(w in q_lower for w in ("recent", "list", "show my transactions", "history")):
            tool_name = "list_transactions"
            data = TransactionTools.list_transactions(self.db, user_id=self.user_id, limit=10)
            explanation = self._format_list_explanation(data)

        else:
            # Default to overall spending summary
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
        curr = data.get("currency", "USD")
        expenses = data.get("total_expenses", "0.00")
        income = data.get("total_income", "0.00")
        return (
            f"Here is your spending summary:\n\n"
            f"- **Total Expenses:** {curr} {expenses}\n"
            f"- **Total Income:** {curr} {income}\n"
            f"- **Total Transactions:** {count}\n\n"
            f"Net balance for this period: {curr} {float(income) - float(expenses):.2f}."
        )

    def _format_category_explanation(self, data: dict) -> str:
        categories = data.get("categories", [])
        curr = data.get("currency", "USD")
        total = data.get("total_expenses", "0.00")
        if not categories:
            return f"You have recorded {curr} 0.00 in expenses for this period."

        lines = [f"Your total spending of **{curr} {total}** is broken down by category:"]
        for cat in categories:
            lines.append(f"- **{cat['category']}:** {curr} {cat['total_amount']} ({cat['percentage']}%)")
        return "\n".join(lines)

    def _format_largest_explanation(self, data: dict) -> str:
        txs = data.get("transactions", [])
        if not txs:
            return "No matching expense transactions found."

        lines = ["Here are your largest recorded expenses:"]
        for i, tx in enumerate(txs, 1):
            lines.append(
                f"{i}. **{tx['currency']} {tx['amount']}** at {tx['merchant'] or 'Unknown'} "
                f"({tx['category']}) on {tx['date'][:10]}"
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
                f"{tx['merchant'] or 'N/A'} - {tx['category']} on {tx['date'][:10]}"
            )
        return "\n".join(lines)
