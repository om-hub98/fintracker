from datetime import date
import pytest
from app.domain.periods import Period
from app.domain.enums import PeriodType


def test_monthly_period_boundaries():
    # Regular 31-day month
    p1 = Period.for_date(PeriodType.MONTHLY, date(2026, 1, 15))
    assert p1.start == date(2026, 1, 1)
    assert p1.end == date(2026, 1, 31)
    assert p1.total_days() == 31

    # February in leap year 2024
    p_leap = Period.for_date(PeriodType.MONTHLY, date(2024, 2, 10))
    assert p_leap.start == date(2024, 2, 1)
    assert p_leap.end == date(2024, 2, 29)
    assert p_leap.total_days() == 29

    # February in non-leap year 2025
    p_non_leap = Period.for_date(PeriodType.MONTHLY, date(2025, 2, 10))
    assert p_non_leap.start == date(2025, 2, 1)
    assert p_non_leap.end == date(2025, 2, 28)
    assert p_non_leap.total_days() == 28


def test_period_navigation():
    # Jan -> Previous is Dec of previous year
    p_jan = Period.for_date(PeriodType.MONTHLY, date(2026, 1, 1))
    p_dec = p_jan.previous()
    assert p_dec.start == date(2025, 12, 1)
    assert p_dec.end == date(2025, 12, 31)

    # Dec -> Next is Jan of next year
    p_next = p_dec.next()
    assert p_next.start == date(2026, 1, 1)
    assert p_next.end == date(2026, 1, 31)


def test_quarterly_period_boundaries():
    # Q1
    q1 = Period.for_date(PeriodType.QUARTERLY, date(2026, 2, 15))
    assert q1.start == date(2026, 1, 1)
    assert q1.end == date(2026, 3, 31)

    # Q4
    q4 = Period.for_date(PeriodType.QUARTERLY, date(2026, 11, 15))
    assert q4.start == date(2026, 10, 1)
    assert q4.end == date(2026, 12, 31)

    # Q1 previous -> Q4 of previous year
    prev_q = q1.previous()
    assert prev_q.start == date(2025, 10, 1)
    assert prev_q.end == date(2025, 12, 31)


def test_elapsed_and_remaining_days():
    p = Period(type=PeriodType.MONTHLY, start=date(2026, 11, 1), end=date(2026, 11, 30))
    assert p.total_days() == 30

    # Before start
    assert p.elapsed_days(date(2026, 10, 31)) == 0
    assert p.remaining_days(date(2026, 10, 31)) == 30

    # Mid month (Nov 10)
    assert p.elapsed_days(date(2026, 11, 10)) == 10
    assert p.remaining_days(date(2026, 11, 10)) == 20

    # Last day (Nov 30)
    assert p.elapsed_days(date(2026, 11, 30)) == 30
    assert p.remaining_days(date(2026, 11, 30)) == 0

    # After end
    assert p.elapsed_days(date(2026, 12, 5)) == 30
    assert p.remaining_days(date(2026, 12, 5)) == 0


def test_period_contains():
    p = Period(type=PeriodType.MONTHLY, start=date(2026, 11, 1), end=date(2026, 11, 30))
    assert p.contains(date(2026, 11, 15)) is True
    assert p.contains(date(2026, 11, 1)) is True
    assert p.contains(date(2026, 11, 30)) is True
    assert p.contains(date(2026, 10, 31)) is False
    assert p.contains(date(2026, 12, 1)) is False
