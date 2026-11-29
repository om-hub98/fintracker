from decimal import Decimal, ROUND_HALF_UP
from typing import Optional, Union

TWO_PLACES = Decimal("0.01")
ZERO = Decimal("0.00")


def quantize(amount: Union[Decimal, str, int, float, None]) -> Decimal:
    """Quantizes an amount to 2 decimal places using ROUND_HALF_UP."""
    if amount is None:
        return ZERO
    if isinstance(amount, float):
        d = Decimal(str(amount))
    elif isinstance(amount, (int, str)):
        d = Decimal(str(amount))
    elif isinstance(amount, Decimal):
        d = amount
    else:
        d = Decimal(str(amount))
    return d.quantize(TWO_PLACES, rounding=ROUND_HALF_UP)


def safe_ratio(
    numerator: Union[Decimal, str, int, float],
    denominator: Union[Decimal, str, int, float],
) -> Optional[Decimal]:
    """Computes numerator / denominator. Returns None if denominator is zero."""
    num = quantize(numerator)
    den = quantize(denominator)
    if den == Decimal("0.00"):
        return None
    return num / den


def pct(
    numerator: Union[Decimal, str, int, float],
    denominator: Union[Decimal, str, int, float],
) -> Optional[float]:
    """
    Computes (numerator / denominator) * 100.
    Returns None if denominator is zero.
    Result is rounded to 2 decimal places.
    """
    ratio = safe_ratio(numerator, denominator)
    if ratio is None:
        return None
    return round(float(ratio * Decimal("100")), 2)
