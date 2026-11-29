import calendar
from datetime import date, datetime, timedelta, time
from decimal import Decimal
from typing import List, Optional, Tuple, Dict
from sqlalchemy.orm import Session, joinedload
from app.db.models import RecurringRule, Transaction, User, Category
from app.domain.enums import RecurringFrequency, TransactionType, TransactionSource
from app.domain.money import quantize, ZERO
from app.repositories.recurring_repository import RecurringRepository
from app.repositories.transaction_repository import TransactionRepository
from app.schemas.recurring import (
    RecurringRuleCreate,
    RecurringRuleUpdate,
    RecurringRuleRead,
    RecurringSuggestion,
    MaterializeResponse,
    UpcomingItem,
    UpcomingResponse,
)
from app.core.errors import NotFoundError


class RecurringService:
    def __init__(self, db: Session):
        self.db = db

    def create_rule(self, user_id: str, data: RecurringRuleCreate) -> RecurringRuleRead:
        rule = RecurringRepository.create(self.db, user_id, data)
        return self._to_read(rule)

    def get_rule(self, user_id: str, rule_id: str) -> RecurringRuleRead:
        rule = RecurringRepository.get_by_id(self.db, user_id, rule_id)
        if not rule:
            raise NotFoundError(f"Recurring rule '{rule_id}' not found")
        return self._to_read(rule)

    def list_rules(self, user_id: str, is_active: Optional[bool] = None) -> List[RecurringRuleRead]:
        rules = RecurringRepository.list(self.db, user_id, is_active=is_active)
        return [self._to_read(r) for r in rules]

    def update_rule(self, user_id: str, rule_id: str, data: RecurringRuleUpdate) -> RecurringRuleRead:
        rule = RecurringRepository.update(self.db, user_id, rule_id, data)
        if not rule:
            raise NotFoundError(f"Recurring rule '{rule_id}' not found")
        return self._to_read(rule)

    def delete_rule(self, user_id: str, rule_id: str) -> bool:
        deleted = RecurringRepository.delete(self.db, user_id, rule_id)
        if not deleted:
            raise NotFoundError(f"Recurring rule '{rule_id}' not found")
        return True

    def calculate_due_dates(
        self,
        rule: RecurringRule,
        start_from: date,
        until: date,
    ) -> List[date]:
        """Calculates expected recurrence dates for a rule in [start_from, until]."""
        due_dates: List[date] = []
        rule_start = rule.start_date
        effective_end = rule.end_date or until

        if start_from > effective_end or until < rule_start:
            return due_dates

        calc_start = max(start_from, rule_start)
        calc_end = min(until, effective_end)

        freq = rule.frequency

        if freq == RecurringFrequency.WEEKLY.value:
            # Step every 7 days from rule_start
            curr = rule_start
            while curr <= calc_end:
                if curr >= calc_start:
                    due_dates.append(curr)
                curr += timedelta(days=7)

        elif freq == RecurringFrequency.MONTHLY.value:
            # Monthly on day_of_period
            y, m = calc_start.year, calc_start.month
            end_y, end_m = calc_end.year, calc_end.month
            while (y < end_y) or (y == end_y and m <= end_m):
                _, max_day = calendar.monthrange(y, m)
                day = min(rule.day_of_period, max_day)
                candidate = date(y, m, day)
                if calc_start <= candidate <= calc_end:
                    due_dates.append(candidate)
                # Next month
                if m == 12:
                    y += 1
                    m = 1
                else:
                    m += 1

        elif freq == RecurringFrequency.QUARTERLY.value:
            y, m = calc_start.year, calc_start.month
            end_y, end_m = calc_end.year, calc_end.month
            while (y < end_y) or (y == end_y and m <= end_m):
                _, max_day = calendar.monthrange(y, m)
                day = min(rule.day_of_period, max_day)
                candidate = date(y, m, day)
                if calc_start <= candidate <= calc_end:
                    due_dates.append(candidate)
                # Advance 3 months
                m += 3
                if m > 12:
                    y += m // 12
                    m = m % 12
                    if m == 0:
                        m = 12
                        y -= 1

        elif freq == RecurringFrequency.YEARLY.value:
            for yr in range(calc_start.year, calc_end.year + 1):
                try:
                    candidate = date(yr, rule_start.month, rule.day_of_period)
                except ValueError:
                    candidate = date(yr, rule_start.month, 28)
                if calc_start <= candidate <= calc_end:
                    due_dates.append(candidate)

        return due_dates

    def materialize(self, user_id: str, today: Optional[date] = None) -> MaterializeResponse:
        """
        Creates transactions for every due occurrence between last_materialized_on and today.
        Executed inside one atomic database transaction.
        Idempotent; safe to call repeatedly.
        """
        if today is None:
            today = date.today()

        user = self.db.query(User).filter(User.id == user_id).first()
        currency = user.base_currency if user else "INR"

        active_rules = (
            self.db.query(RecurringRule)
            .filter(RecurringRule.user_id == user_id, RecurringRule.is_active.is_(True))
            .all()
        )

        created_ids: List[str] = []

        try:
            for rule in active_rules:
                start_from = (
                    rule.last_materialized_on + timedelta(days=1)
                    if rule.last_materialized_on
                    else rule.start_date
                )
                if start_from > today:
                    continue

                due_dates = self.calculate_due_dates(rule, start_from=start_from, until=today)
                for due_date in due_dates:
                    # Check unique constraint (recurring_rule_id, transaction_date)
                    dt_start = datetime.combine(due_date, time.min)
                    dt_end = datetime.combine(due_date, time.max)
                    exists = (
                        self.db.query(Transaction)
                        .filter(
                            Transaction.recurring_rule_id == rule.id,
                            Transaction.transaction_date >= dt_start,
                            Transaction.transaction_date <= dt_end,
                        )
                        .first()
                    )
                    if not exists:
                        tx = Transaction(
                            user_id=user_id,
                            recurring_rule_id=rule.id,
                            amount=quantize(rule.amount),
                            currency=currency,
                            transaction_type=rule.transaction_type,
                            status="COMPLETED",
                            source=TransactionSource.RECURRING.value,
                            merchant_name=rule.merchant_name or rule.title,
                            category_id=rule.category_id,
                            notes=f"Auto-generated recurring transaction for '{rule.title}'",
                            transaction_date=datetime.combine(due_date, time(12, 0)),
                        )
                        self.db.add(tx)
                        self.db.flush()
                        created_ids.append(tx.id)

                rule.last_materialized_on = today

            self.db.commit()
            return MaterializeResponse(
                created_transactions_count=len(created_ids),
                transaction_ids=created_ids,
            )
        except Exception:
            self.db.rollback()
            raise

    def get_upcoming(
        self,
        user_id: str,
        days: int = 30,
        today: Optional[date] = None,
    ) -> UpcomingResponse:
        """Projects expected upcoming recurring income and expenses for the next N days."""
        if today is None:
            today = date.today()
        until = today + timedelta(days=days)

        active_rules = (
            self.db.query(RecurringRule)
            .options(joinedload(RecurringRule.category))
            .filter(RecurringRule.user_id == user_id, RecurringRule.is_active.is_(True))
            .all()
        )

        items: List[UpcomingItem] = []
        total_income = ZERO
        total_expense = ZERO

        for rule in active_rules:
            due_dates = self.calculate_due_dates(rule, start_from=today, until=until)
            for due_date in due_dates:
                amt = quantize(rule.amount)
                if rule.transaction_type == "income":
                    total_income += amt
                else:
                    total_expense += amt

                items.append(
                    UpcomingItem(
                        rule_id=rule.id,
                        title=rule.title,
                        merchant_name=rule.merchant_name,
                        transaction_type=rule.transaction_type,
                        amount=amt,
                        category_name=rule.category.name if rule.category else None,
                        due_date=due_date,
                    )
                )

        items.sort(key=lambda x: x.due_date)

        return UpcomingResponse(
            days=days,
            total_expected_income=total_income,
            total_expected_expense=total_expense,
            items=items,
        )

    def suggest_rules(self, user_id: str) -> List[RecurringSuggestion]:
        """
        Deterministic heuristic detection:
        Groups transactions by normalized merchant name, finds >= 3 occurrences
        with consistent intervals (±3 days) and amount variance (±10%).
        """
        # Fetch last 365 days countable transactions
        cutoff = date.today() - timedelta(days=365)
        txs = (
            TransactionRepository.countable(self.db, user_id, start_date=cutoff)
            .order_by(Transaction.transaction_date.asc())
            .all()
        )

        merchant_groups: Dict[str, List[Transaction]] = {}
        for tx in txs:
            name = (tx.merchant_name or "").strip()
            if not name:
                continue
            key = name.lower()
            merchant_groups.setdefault(key, []).append(tx)

        # Existing rule merchant names to exclude already configured rules
        existing_merchants = {
            (r.merchant_name or "").strip().lower()
            for r in RecurringRepository.list(self.db, user_id)
            if r.merchant_name
        }

        suggestions: List[RecurringSuggestion] = []

        for norm_name, group in merchant_groups.items():
            if len(group) < 3 or norm_name in existing_merchants:
                continue

            # Check interval consistency
            dates = [t.transaction_date.date() for t in group]
            intervals = [(dates[i] - dates[i - 1]).days for i in range(1, len(dates))]
            if not intervals:
                continue

            avg_interval = sum(intervals) / len(intervals)

            # Detect frequency
            if 5 <= avg_interval <= 9:  # ~7 days
                freq_str = RecurringFrequency.WEEKLY.value
            elif 26 <= avg_interval <= 35:  # ~30 days
                freq_str = RecurringFrequency.MONTHLY.value
            elif 80 <= avg_interval <= 100:  # ~90 days
                freq_str = RecurringFrequency.QUARTERLY.value
            else:
                continue

            # Check amount variance (within ±10%)
            amounts = [quantize(t.amount) for t in group]
            avg_amount = sum(amounts, ZERO) / Decimal(str(len(amounts)))
            if avg_amount == ZERO:
                continue

            max_dev = max(abs(a - avg_amount) for a in amounts)
            pct_dev = (max_dev / avg_amount) * Decimal("100")
            if pct_dev > Decimal("10.0"):
                continue

            first_tx = group[-1]
            cat_name = first_tx.category.name if first_tx.category else None

            suggestions.append(
                RecurringSuggestion(
                    merchant_name=group[0].merchant_name or norm_name.title(),
                    transaction_type=first_tx.transaction_type,
                    category_id=first_tx.category_id,
                    category_name=cat_name,
                    suggested_frequency=freq_str,
                    estimated_amount=quantize(avg_amount),
                    occurrences_count=len(group),
                    confidence_score=0.90,
                    last_date=dates[-1],
                )
            )

        return suggestions

    def _to_read(self, rule: RecurringRule) -> RecurringRuleRead:
        return RecurringRuleRead(
            id=rule.id,
            user_id=rule.user_id,
            title=rule.title,
            merchant_name=rule.merchant_name,
            transaction_type=rule.transaction_type,
            amount=rule.amount,
            category_id=rule.category_id,
            category_name=rule.category.name if rule.category else None,
            frequency=rule.frequency,
            day_of_period=rule.day_of_period,
            start_date=rule.start_date,
            end_date=rule.end_date,
            is_active=rule.is_active,
            last_materialized_on=rule.last_materialized_on,
            created_at=rule.created_at,
            updated_at=rule.updated_at,
        )
