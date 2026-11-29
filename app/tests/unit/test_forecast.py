from datetime import date
from decimal import Decimal
from app.domain.periods import Period
from app.domain.enums import PeriodType
from app.domain.money import quantize


def test_forecast_formula_deterministic():
    # Deterministic formula test:
    # month has 30 days. Today is day 10. Elapsed = 10, remaining = 20.
    # actual non-recurring spend = 3,000.
    # expected recurring expenses still due = 500.
    # variable_daily_rate = 3,000 / 10 = 300 / day.
    # projected variable expense = 300 * 20 = 6,000.
    # total projected expense = 3,000 + 500 + 6,000 = 9,500.
    period = Period(type=PeriodType.MONTHLY, start=date(2026, 11, 1), end=date(2026, 11, 30))
    today = date(2026, 11, 10)
    elapsed = period.elapsed_days(today)
    remaining = period.remaining_days(today)

    actual_non_recurring = Decimal("3000.00")
    recurring_due = Decimal("500.00")

    daily_rate = actual_non_recurring / Decimal(str(elapsed))
    assert daily_rate == Decimal("300.00")

    projected_variable = daily_rate * Decimal(str(remaining))
    assert projected_variable == Decimal("6000.00")

    total_projected = actual_non_recurring + recurring_due + projected_variable
    assert total_projected == Decimal("9500.00")
