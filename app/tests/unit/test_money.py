from decimal import Decimal
from app.domain.money import quantize, safe_ratio, pct, ZERO


def test_quantize():
    assert quantize("45.555") == Decimal("45.56")
    assert quantize("45.554") == Decimal("45.55")
    assert quantize(100) == Decimal("100.00")
    assert quantize(45.5) == Decimal("45.50")
    assert quantize(None) == ZERO


def test_safe_ratio():
    assert safe_ratio(Decimal("50.00"), Decimal("100.00")) == Decimal("0.5")
    assert safe_ratio(Decimal("50.00"), Decimal("0.00")) is None
    assert safe_ratio(Decimal("0.00"), Decimal("100.00")) == Decimal("0.00")


def test_pct():
    assert pct(Decimal("50.00"), Decimal("100.00")) == 50.0
    assert pct(Decimal("1.00"), Decimal("3.00")) == 33.33
    assert pct(Decimal("50.00"), Decimal("0.00")) is None
    assert pct(Decimal("0.00"), Decimal("100.00")) == 0.0
