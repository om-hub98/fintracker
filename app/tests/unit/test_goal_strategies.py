from datetime import date
from decimal import Decimal
from app.domain.periods import Period
from app.domain.enums import PeriodType
from app.services.goal_progress.base import ProgressStrategy


def test_evaluate_projection_higher_is_better():
    # Target: 10,000. Current: 5,000 on day 15 of 30.
    period = Period(type=PeriodType.MONTHLY, start=date(2026, 11, 1), end=date(2026, 11, 30))
    today = date(2026, 11, 15)  # 15 elapsed, 15 remaining

    # Run rate: 5000 / 15 * 15 = 5000 projected remaining => total projected: 10000 => on_track
    projected, status, remaining, low_conf = ProgressStrategy.evaluate_projection_and_status(
        current=Decimal("5000.00"),
        target=Decimal("10000.00"),
        period=period,
        today=today,
        higher_is_better=True,
    )
    assert projected == Decimal("10000.00")
    assert status == "on_track"
    assert remaining == 15
    assert low_conf is False


def test_evaluate_projection_lower_is_better_exceeded():
    # Spending cap target: 5,000. Current: 6,000 on day 10.
    period = Period(type=PeriodType.MONTHLY, start=date(2026, 11, 1), end=date(2026, 11, 30))
    today = date(2026, 11, 10)

    projected, status, remaining, low_conf = ProgressStrategy.evaluate_projection_and_status(
        current=Decimal("6000.00"),
        target=Decimal("5000.00"),
        period=period,
        today=today,
        higher_is_better=False,
    )
    assert status == "exceeded"


def test_low_confidence_flag():
    # Only 3 days elapsed (< 7 days) => low_confidence must be True
    period = Period(type=PeriodType.MONTHLY, start=date(2026, 11, 1), end=date(2026, 11, 30))
    today = date(2026, 11, 3)

    _, _, _, low_conf = ProgressStrategy.evaluate_projection_and_status(
        current=Decimal("1000.00"),
        target=Decimal("5000.00"),
        period=period,
        today=today,
        higher_is_better=True,
    )
    assert low_conf is True
