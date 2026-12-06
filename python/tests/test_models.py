"""Тести об'єктної моделі: властивості, підтипи, рівність, dataclass і протокол."""

from dataclasses import FrozenInstanceError
import pytest

from kzp_lab06.analysis import stock_value_by_manufacturer, weighted_value_by_manufacturer
from kzp_lab06.models import OriginalPart, ReplacementPart, StockSummary, ValuablePart


def test_part_properties_and_validation() -> None:
    """Перевіряє коректне оновлення властивостей та відхилення хибних значень."""
    part = OriginalPart("BRK-001", "Гальмівні колодки", 10, 1250.5, "АвтоПостач")
    part.quantity = 0
    part.price = 0.0
    assert part.quantity == 0
    assert part.price == 0.0

    with pytest.raises(ValueError):
        part.article = "   "
    with pytest.raises(ValueError):
        part.name = ""
    with pytest.raises(ValueError):
        part.manufacturer = ""
    with pytest.raises(ValueError):
        part.quantity = -1
    with pytest.raises(ValueError):
        part.quantity = True
    with pytest.raises(ValueError):
        part.price = -5.0
    with pytest.raises(ValueError):
        part.price = float("nan")


def test_subtypes_polymorphic_stock_value() -> None:
    """Перевіряє різну реалізацію stock_value() для OriginalPart та ReplacementPart."""
    original = OriginalPart("BRK-001", "Колодки", 10, 100.0, "АвтоПостач")
    replacement = ReplacementPart("BRK-001-R", "Колодки аналог", 10, 100.0, "АвтоПостач")
    assert original.base_value() == 1000.0
    assert replacement.base_value() == 1000.0
    assert original.stock_value() == 1000.0
    assert replacement.stock_value() == 850.0


def test_special_methods_and_equality() -> None:
    """Перевіряє __str__, __repr__ та __eq__ між однаковими та різними підтипами."""
    p1 = OriginalPart("TIM-008", "Ремінь ГРМ", 7, 2100.0, "АвтоПостач")
    p2 = OriginalPart("TIM-008", "Ремінь ГРМ", 7, 2100.0, "АвтоПостач")
    p3 = ReplacementPart("TIM-008", "Ремінь ГРМ", 7, 2100.0, "АвтоПостач")

    assert p1 == p2
    assert p1 != p3
    assert "TIM-008" in str(p1)
    assert "OriginalPart(" in repr(p1)


def test_stock_summary_is_frozen_dataclass() -> None:
    """Перевіряє незмінність StockSummary (frozen=True)."""
    summary = StockSummary(
        total_records=1,
        threshold=10,
        deficit_parts=(),
        manufacturers=("АвтоПостач",),
        value_by_manufacturer=(("АвтоПостач", 500.0),),
        total_value=500.0,
        weighted_value=425.0,
    )
    with pytest.raises(FrozenInstanceError):
        summary.total_value = 999.0  # type: ignore[misc]


def test_protocol_duck_typing_without_inheritance() -> None:
    """Перевіряє роботу функцій аналізу з довільним об'єктом за контрактом ValuablePart."""

    class CustomItem:
        article = "CST-1"
        name = "Спецдеталь"
        manufacturer = "СпецЗавод"
        quantity = 2
        price = 500.0

        def base_value(self) -> float:
            return 1000.0

        def stock_value(self) -> float:
            return 900.0

    items: list[ValuablePart] = [CustomItem()]
    assert stock_value_by_manufacturer(items) == {"СпецЗавод": 1000.0}
    assert weighted_value_by_manufacturer(items) == {"СпецЗавод": 900.0}
