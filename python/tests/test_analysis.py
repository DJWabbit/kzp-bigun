"""Тести обчислень над записами складу."""

import pytest

from kzp_lab06.analysis import (
    find_deficit_parts,
    stock_value_by_manufacturer,
    summarize_stock,
    unique_manufacturers,
)


def part(article: str, quantity: int, price: float, manufacturer: str) -> dict[str, object]:
    """Створює запис для тесту."""
    return {
        "article": article,
        "name": "Деталь",
        "quantity": quantity,
        "price": price,
        "manufacturer": manufacturer,
    }


RECORDS = [
    part("BRK-001", 12, 1250.5, "АвтоПостач"),
    part("OIL-101-R", 10, 780.0, "Мотор-Сервіс"),
    part("TIM-008", 7, 2100.0, "АвтоПостач"),
    part("LMP-055-R", 9, 150.0, "АвтоПостач"),
]


def test_deficit_excludes_threshold_value() -> None:
    """Перевіряє межу: запис із залишком 10 не є дефіцитним."""
    articles = [record["article"] for record in find_deficit_parts(RECORDS)]

    assert articles == ["TIM-008", "LMP-055-R"]


def test_deficit_uses_given_threshold() -> None:
    """Перевіряє інший поріг і порожній результат відбору."""
    assert len(find_deficit_parts(RECORDS, threshold=11)) == 3
    assert find_deficit_parts(RECORDS, threshold=0) == []
    assert find_deficit_parts([], threshold=10) == []


def test_manufacturers_have_no_duplicates() -> None:
    """Перевіряє множину виробників за повторів."""
    assert unique_manufacturers(RECORDS) == {"АвтоПостач", "Мотор-Сервіс"}
    assert unique_manufacturers([]) == set()


def test_stock_value_by_manufacturer_is_sorted() -> None:
    """Перевіряє суми та сталий порядок ключів."""
    values = stock_value_by_manufacturer(list(reversed(RECORDS)))

    assert list(values) == ["АвтоПостач", "Мотор-Сервіс"]
    assert values["АвтоПостач"] == pytest.approx(31056.0)
    assert values["Мотор-Сервіс"] == pytest.approx(7800.0)
    assert stock_value_by_manufacturer([]) == {}


def test_summary_with_metrics_and_labels() -> None:
    """Перевіряє *args, **kwargs і типовий поріг."""
    summary = summarize_stock(RECORDS, "quantity", "price", "value", quantity="Одиниць")

    assert summary["total_records"] == 4
    assert len(summary["deficit_parts"]) == 2
    assert summary["Одиниць"] == 38
    assert isinstance(summary["Одиниць"], int)
    assert summary["price"] == pytest.approx(4280.5)
    assert summary["value"] == pytest.approx(38856.0)
    assert summary["total_value"] == pytest.approx(38856.0)


def test_summary_without_metrics_and_for_empty_input() -> None:
    """Перевіряє зведення без метрик і для порожнього входу."""
    summary = summarize_stock([], "value", threshold=5)

    assert summary["total_records"] == 0
    assert summary["deficit_parts"] == []
    assert summary["manufacturers"] == set()
    assert summary["value_by_manufacturer"] == {}
    assert summary["value"] == 0
    assert "value" not in summarize_stock(RECORDS)


def test_summary_rejects_unknown_metric_and_label() -> None:
    """Перевіряє, що помилка в назві не створює неповний звіт."""
    with pytest.raises(ValueError, match="Невідома метрика: weight"):
        summarize_stock(RECORDS, "weight")
    with pytest.raises(ValueError, match="Підпис для невідомої метрики: value"):
        summarize_stock(RECORDS, "quantity", value="Сума")
