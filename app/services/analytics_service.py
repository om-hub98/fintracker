from datetime import date
from decimal import Decimal
from typing import Optional, List, Tuple, Dict
from sqlalchemy import desc
from sqlalchemy.orm import Session
from app.db.models import User, Category, Transaction
from app.domain.periods import Period
from app.domain.enums import PeriodType
from app.domain.money import quantize, safe_ratio, pct, ZERO
from app.repositories.transaction_repository import TransactionRepository
from app.schemas.analytics import (
    SpendingSummary,
    CategoryBreakdownResponse,
    CategoryBreakdownItem,
    PeriodInfo,
    TrendsResponse,
    TrendItem,
    PeriodComparisonResponse,
    CategoryDeltaItem,
)
from app.schemas.transaction import TransactionRead


class AnalyticsService:
    def __init__(self, db: Session):
        self.db = db

    def _resolve_period_and_dates(
        self,
        period_type: Optional[str] = None,
        anchor: Optional[date] = None,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
    ) -> Tuple[Optional[Period], Optional[date], Optional[date]]:
        if period_type:
            p = Period.for_date(PeriodType(period_type), anchor or date.today())
            return p, p.start, p.end
        elif start_date and end_date:
            p = Period(type=PeriodType.CUSTOM, start=start_date, end=end_date)
            return p, start_date, end_date
        return None, start_date, end_date

    def get_summary(
        self,
        user_id: str,
        period_type: Optional[str] = None,
        anchor: Optional[date] = None,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
        currency: Optional[str] = None,
    ) -> SpendingSummary:
        p, s_date, e_date = self._resolve_period_and_dates(period_type, anchor, start_date, end_date)
        user = self.db.query(User).filter(User.id == user_id).first()
        curr = currency or (user.base_currency if user else "INR")

        txs = TransactionRepository.countable(
            self.db,
            user_id=user_id,
            start_date=s_date,
            end_date=e_date,
        ).all()

        total_expenses = ZERO
        total_income = ZERO

        for tx in txs:
            amt = quantize(tx.amount)
            if tx.transaction_type == "expense":
                total_expenses += amt
            elif tx.transaction_type == "income":
                total_income += amt

        net_savings = total_income - total_expenses

        # Savings rate: (income - expense) / income. None when income is zero
        savings_rate = None
        if total_income > ZERO:
            savings_rate = round(float((net_savings / total_income) * Decimal("100")), 2)

        period_info = None
        if p:
            period_info = PeriodInfo(type=p.type.value, start=p.start, end=p.end)

        return SpendingSummary(
            period=period_info,
            start_date=s_date,
            end_date=e_date,
            currency=curr,
            total_expenses=total_expenses,
            total_income=total_income,
            net_savings=net_savings,
            savings_rate=savings_rate,
            transaction_count=len(txs),
        )

    def get_category_breakdown(
        self,
        user_id: str,
        period_type: Optional[str] = None,
        anchor: Optional[date] = None,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
        currency: Optional[str] = None,
    ) -> CategoryBreakdownResponse:
        p, s_date, e_date = self._resolve_period_and_dates(period_type, anchor, start_date, end_date)
        user = self.db.query(User).filter(User.id == user_id).first()
        curr = currency or (user.base_currency if user else "INR")

        txs = TransactionRepository.countable(
            self.db,
            user_id=user_id,
            start_date=s_date,
            end_date=e_date,
        ).filter(Transaction.transaction_type == "expense").all()

        total_expenses = ZERO
        cat_map: Dict[Optional[str], Dict[str, any]] = {}

        for tx in txs:
            amt = quantize(tx.amount)
            total_expenses += amt
            cat_id = tx.category_id
            if cat_id not in cat_map:
                cat_name = tx.category.name if tx.category else "Uncategorized"
                cat_map[cat_id] = {"name": cat_name, "total": ZERO, "count": 0}
            cat_map[cat_id]["total"] += amt
            cat_map[cat_id]["count"] += 1

        items: List[CategoryBreakdownItem] = []
        for cat_id, data in sorted(cat_map.items(), key=lambda x: x[1]["total"], reverse=True):
            pct_share = round(float((data["total"] / total_expenses) * 100), 2) if total_expenses > ZERO else 0.0
            items.append(
                CategoryBreakdownItem(
                    category_id=cat_id,
                    category_name=data["name"],
                    total_amount=data["total"],
                    percentage=pct_share,
                    transaction_count=data["count"],
                )
            )

        period_info = None
        if p:
            period_info = PeriodInfo(type=p.type.value, start=p.start, end=p.end)

        return CategoryBreakdownResponse(
            period=period_info,
            start_date=s_date,
            end_date=e_date,
            currency=curr,
            total_expenses=total_expenses,
            categories=items,
        )

    def get_largest_transactions(
        self,
        user_id: str,
        limit: int = 5,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
    ) -> List[TransactionRead]:
        query = TransactionRepository.countable(
            self.db,
            user_id=user_id,
            start_date=start_date,
            end_date=end_date,
        ).filter(Transaction.transaction_type == "expense")

        txs = query.order_by(desc(Transaction.amount)).limit(limit).all()
        return [TransactionRead.model_validate(tx) for tx in txs]

    def get_trends(
        self,
        user_id: str,
        months_count: int = 6,
        anchor: Optional[date] = None,
    ) -> TrendsResponse:
        user = self.db.query(User).filter(User.id == user_id).first()
        curr = user.base_currency if user else "INR"

        curr_period = Period.for_date(PeriodType.MONTHLY, anchor or date.today())
        periods: List[Period] = [curr_period]
        for _ in range(months_count - 1):
            curr_period = curr_period.previous()
            periods.append(curr_period)
        periods.reverse()

        trends: List[TrendItem] = []
        for p in periods:
            summary = self.get_summary(user_id=user_id, start_date=p.start, end_date=p.end, currency=curr)
            month_str = f"{p.start.year:04d}-{p.start.month:02d}"
            trends.append(
                TrendItem(
                    month=month_str,
                    income=summary.total_income,
                    expense=summary.total_expenses,
                    net=summary.net_savings,
                    savings_rate=summary.savings_rate,
                )
            )

        return TrendsResponse(currency=curr, trends=trends)

    def compare_periods(
        self,
        user_id: str,
        period_type: str = "monthly",
        anchor: Optional[date] = None,
        comparison_type: str = "previous_period",
    ) -> PeriodComparisonResponse:
        user = self.db.query(User).filter(User.id == user_id).first()
        curr = user.base_currency if user else "INR"

        curr_period = Period.for_date(PeriodType(period_type), anchor or date.today())
        if comparison_type == "same_period_last_year":
            prev_period = curr_period.same_period_last_year()
        else:
            prev_period = curr_period.previous()

        curr_summary = self.get_summary(user_id, start_date=curr_period.start, end_date=curr_period.end, currency=curr)
        prev_summary = self.get_summary(user_id, start_date=prev_period.start, end_date=prev_period.end, currency=curr)

        curr_breakdown = self.get_category_breakdown(user_id, start_date=curr_period.start, end_date=curr_period.end, currency=curr)
        prev_breakdown = self.get_category_breakdown(user_id, start_date=prev_period.start, end_date=prev_period.end, currency=curr)

        income_delta = curr_summary.total_income - prev_summary.total_income
        expense_delta = curr_summary.total_expenses - prev_summary.total_expenses
        net_delta = curr_summary.net_savings - prev_summary.net_savings

        # Compare categories
        prev_cat_amounts = {c.category_id: (c.total_amount, c.category_name) for c in prev_breakdown.categories}
        curr_cat_amounts = {c.category_id: (c.total_amount, c.category_name) for c in curr_breakdown.categories}
        all_cat_ids = set(prev_cat_amounts.keys()) | set(curr_cat_amounts.keys())

        deltas: List[CategoryDeltaItem] = []
        for cat_id in all_cat_ids:
            curr_amt, cat_name_c = curr_cat_amounts.get(cat_id, (ZERO, "Uncategorized"))
            prev_amt, cat_name_p = prev_cat_amounts.get(cat_id, (ZERO, "Uncategorized"))
            cat_name = cat_name_c if cat_name_c != "Uncategorized" else cat_name_p

            delta = curr_amt - prev_amt
            pct_chg = round(float(((curr_amt - prev_amt) / prev_amt) * 100), 2) if prev_amt > ZERO else None

            deltas.append(
                CategoryDeltaItem(
                    category_id=cat_id,
                    category_name=cat_name,
                    current_amount=curr_amt,
                    previous_amount=prev_amt,
                    delta_amount=delta,
                    percent_change=pct_chg,
                )
            )

        deltas.sort(key=lambda x: abs(x.delta_amount), reverse=True)

        return PeriodComparisonResponse(
            currency=curr,
            comparison_type=comparison_type,
            current_period=PeriodInfo(type=curr_period.type.value, start=curr_period.start, end=curr_period.end),
            previous_period=PeriodInfo(type=prev_period.type.value, start=prev_period.start, end=prev_period.end),
            income_delta=income_delta,
            expense_delta=expense_delta,
            net_delta=net_delta,
            category_deltas=deltas,
        )
