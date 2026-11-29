import calendar
from dataclasses import dataclass
from datetime import date, timedelta
from typing import Optional
from app.domain.enums import PeriodType


@dataclass(frozen=True)
class Period:
    type: PeriodType
    start: date
    end: date

    def __post_init__(self):
        if self.end < self.start:
            raise ValueError(f"Period end date ({self.end}) cannot be before start date ({self.start})")

    @classmethod
    def for_date(cls, period_type: PeriodType, d: date) -> "Period":
        """Constructs a standard period containing the given date."""
        if period_type == PeriodType.MONTHLY:
            start = date(d.year, d.month, 1)
            _, last_day = calendar.monthrange(d.year, d.month)
            end = date(d.year, d.month, last_day)
            return cls(type=period_type, start=start, end=end)

        elif period_type == PeriodType.QUARTERLY:
            quarter = (d.month - 1) // 3 + 1
            start_month = (quarter - 1) * 3 + 1
            end_month = start_month + 2
            start = date(d.year, start_month, 1)
            _, last_day = calendar.monthrange(d.year, end_month)
            end = date(d.year, end_month, last_day)
            return cls(type=period_type, start=start, end=end)

        elif period_type == PeriodType.YEARLY:
            return cls(
                type=period_type,
                start=date(d.year, 1, 1),
                end=date(d.year, 12, 31),
            )

        elif period_type == PeriodType.CUSTOM:
            return cls(type=period_type, start=d, end=d)

        raise ValueError(f"Unsupported period type: {period_type}")

    @classmethod
    def from_month_str(cls, yyyy_mm: str) -> "Period":
        """Parse 'YYYY-MM' string into a monthly Period."""
        parts = yyyy_mm.split("-")
        if len(parts) != 2:
            raise ValueError(f"Invalid month format '{yyyy_mm}'. Expected 'YYYY-MM'.")
        year, month = int(parts[0]), int(parts[1])
        if not (1 <= month <= 12):
            raise ValueError(f"Invalid month number: {month}")
        start = date(year, month, 1)
        _, last_day = calendar.monthrange(year, month)
        end = date(year, month, last_day)
        return cls(type=PeriodType.MONTHLY, start=start, end=end)

    def previous(self) -> "Period":
        """Returns the preceding Period of the same type."""
        if self.type == PeriodType.MONTHLY:
            if self.start.month == 1:
                prev_year = self.start.year - 1
                prev_month = 12
            else:
                prev_year = self.start.year
                prev_month = self.start.month - 1
            start = date(prev_year, prev_month, 1)
            _, last_day = calendar.monthrange(prev_year, prev_month)
            end = date(prev_year, prev_month, last_day)
            return Period(type=self.type, start=start, end=end)

        elif self.type == PeriodType.QUARTERLY:
            quarter = (self.start.month - 1) // 3 + 1
            if quarter == 1:
                prev_year = self.start.year - 1
                prev_quarter = 4
            else:
                prev_year = self.start.year
                prev_quarter = quarter - 1
            start_month = (prev_quarter - 1) * 3 + 1
            end_month = start_month + 2
            start = date(prev_year, start_month, 1)
            _, last_day = calendar.monthrange(prev_year, end_month)
            end = date(prev_year, end_month, last_day)
            return Period(type=self.type, start=start, end=end)

        elif self.type == PeriodType.YEARLY:
            prev_year = self.start.year - 1
            return Period(
                type=self.type,
                start=date(prev_year, 1, 1),
                end=date(prev_year, 12, 31),
            )

        else:  # CUSTOM
            duration = self.total_days()
            prev_end = self.start - timedelta(days=1)
            prev_start = prev_end - timedelta(days=duration - 1)
            return Period(type=self.type, start=prev_start, end=prev_end)

    def next(self) -> "Period":
        """Returns the succeeding Period of the same type."""
        if self.type == PeriodType.MONTHLY:
            if self.start.month == 12:
                next_year = self.start.year + 1
                next_month = 1
            else:
                next_year = self.start.year
                next_month = self.start.month + 1
            start = date(next_year, next_month, 1)
            _, last_day = calendar.monthrange(next_year, next_month)
            end = date(next_year, next_month, last_day)
            return Period(type=self.type, start=start, end=end)

        elif self.type == PeriodType.QUARTERLY:
            quarter = (self.start.month - 1) // 3 + 1
            if quarter == 4:
                next_year = self.start.year + 1
                next_quarter = 1
            else:
                next_year = self.start.year
                next_quarter = quarter + 1
            start_month = (next_quarter - 1) * 3 + 1
            end_month = start_month + 2
            start = date(next_year, start_month, 1)
            _, last_day = calendar.monthrange(next_year, end_month)
            end = date(next_year, end_month, last_day)
            return Period(type=self.type, start=start, end=end)

        elif self.type == PeriodType.YEARLY:
            next_year = self.start.year + 1
            return Period(
                type=self.type,
                start=date(next_year, 1, 1),
                end=date(next_year, 12, 31),
            )

        else:  # CUSTOM
            duration = self.total_days()
            next_start = self.end + timedelta(days=1)
            next_end = next_start + timedelta(days=duration - 1)
            return Period(type=self.type, start=next_start, end=next_end)

    def same_period_last_year(self) -> "Period":
        """Returns the identical period for the previous calendar year."""
        try:
            prev_start = self.start.replace(year=self.start.year - 1)
        except ValueError:  # Leap day Feb 29
            prev_start = self.start.replace(year=self.start.year - 1, day=28)

        try:
            prev_end = self.end.replace(year=self.end.year - 1)
        except ValueError:
            prev_end = self.end.replace(year=self.end.year - 1, day=28)

        return Period(type=self.type, start=prev_start, end=prev_end)

    def total_days(self) -> int:
        """Total inclusive days in the period."""
        return (self.end - self.start).days + 1

    def elapsed_days(self, today: date) -> int:
        """Number of elapsed days clamped to [0, total_days]."""
        if today < self.start:
            return 0
        if today > self.end:
            return self.total_days()
        return (today - self.start).days + 1

    def remaining_days(self, today: date) -> int:
        """Number of remaining days after today clamped to [0, total_days]."""
        if today < self.start:
            return self.total_days()
        if today >= self.end:
            return 0
        return (self.end - today).days

    def contains(self, d: date) -> bool:
        """Checks if a given date falls within the period inclusive."""
        return self.start <= d <= self.end
