"""Тести обчислень над об'єктами складу."""

import pytest

from kzp_lab06.analysis import (
    find_deficit_parts,
    stock_value_by_manufacturer,
    summarize_stock,
    unique_manufacturers,
    weighted_value_by_manufacturer,
)
from kzp_lab06.models import OriginalPart, Part, ReplacementPart

RECORDS: list[Part] = [
    OriginalPart("BRK-001", "Деталь", 12, 1250.5, "АвтоПостач"),
    ReplacementPart("OIL-101-R", "Деталь", 10, 780.0, "Мотор-Сервіс"),
    OriginalPart("TIM-008", "Деталь", 7, 2100.0, "АвтоПостач"),
    ReplacementPart("LMP-055-R", "Деталь", 9, 150.0, "АвтоПостач"),
]


def test_deficit_excludes_threshold_value() -> None:
    """Перевіряє межу: запис із залишком 10 не є дефіцитним, порядок – за артикулом."""
    articles = [part.article for part in find_deficit_parts(RECORDS)]

    assert articles == ["LMP-055-R", "TIM-008"]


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


def test_weighted_value_uses_subtype_formula() -> None:
    """Перевіряє спільну функцію на об'єктах обох підтипів."""
    values = weighted_value_by_manufacturer(RECORDS)

    assert values["АвтоПостач"] == pytest.approx(15006.0 + 14700.0 + 1350.0 * 0.85)
    assert values["Мотор-Сервіс"] == pytest.approx(7800.0 * 0.85)


def test_summary_with_metrics_and_labels() -> None:
    """Перевіряє *args, **kwargs і типовий поріг."""
    summary = summarize_stock(RECORDS, "quantity", "price", "value", quantity="Одиниць")
    metrics = dict(summary.extra_metrics)

    assert summary.total_records == 4
    assert len(summary.deficit_parts) == 2
    assert metrics["Одиниць"] == 38
    assert isinstance(metrics["Одиниць"], int)
    assert metrics["price"] == pytest.approx(4280.5)
    assert metrics["value"] == pytest.approx(38856.0)
    assert summary.total_value == pytest.approx(38856.0)
    assert summary.weighted_value == pytest.approx(38856.0 - (7800.0 + 1350.0) * 0.15)


def test_summary_without_metrics_and_for_empty_input() -> None:
    """Перевіряє зведення без метрик і для порожнього входу."""
    summary = summarize_stock([], "value", threshold=5)

    assert summary.total_records == 0
    assert summary.threshold == 5
    assert summary.deficit_parts == ()
    assert summary.manufacturers == ()
    assert summary.value_by_manufacturer == ()
    assert summary.extra_metrics == (("value", 0.0),)
    assert summary.weighted_value == 0
    assert summarize_stock(RECORDS).extra_metrics == ()


def test_summary_rejects_unknown_metric_and_label() -> None:
    """Перевіряє, що помилка в назві не створює неповний звіт."""
    with pytest.raises(ValueError, match="Невідома метрика: weight"):
        summarize_stock(RECORDS, "weight")
    with pytest.raises(ValueError, match="Невідомі підписи метрик: value"):
        summarize_stock(RECORDS, "quantity", value="Сума")
