"""Тести крайових даних варіанта, setter-ів, спеціальних методів і CLI."""

from pathlib import Path

import pytest

from kzp_lab06.analysis import find_deficit_parts, summarize_stock
from kzp_lab06.cli import main
from kzp_lab06.loader import load_records
from kzp_lab06.models import OriginalPart, Part, ReplacementPart

DATA = Path(__file__).parent.parent / "data"


@pytest.fixture
def edge() -> list[Part]:
    """Повертає об'єкти з файла крайових даних."""
    return load_records(DATA / "edge.csv")


def test_edge_file_has_both_subtypes(edge: list[Part]) -> None:
    """Перевіряє кількість записів і підтипи у файлі крайових даних."""
    assert len(edge) == 6
    assert [type(part).__name__ for part in edge] == [
        "OriginalPart",
        "OriginalPart",
        "ReplacementPart",
        "ReplacementPart",
        "ReplacementPart",
        "OriginalPart",
    ]


def test_duplicate_rows_are_equal_objects(edge: list[Part]) -> None:
    """Перевіряє рівність дубльованого запису та нерівність різних підтипів."""
    original, duplicate, replacement = edge[0], edge[1], edge[2]

    assert original == duplicate
    assert original is not duplicate
    assert original != replacement
    assert original.base_value() == replacement.base_value()
    assert original.stock_value() > replacement.stock_value()


def test_boundary_values_from_file(edge: list[Part]) -> None:
    """Перевіряє нульові значення та межу порогу дефіциту."""
    assert edge[3].quantity == 0
    assert edge[4].price == 0.0
    assert [part.article for part in find_deficit_parts(edge)] == ["FLT-014-R", "SPK-210"]


def test_summary_for_edge_data(edge: list[Part]) -> None:
    """Перевіряє підсумок для крайових даних."""
    summary = summarize_stock(edge)

    assert summary.total_value == pytest.approx(46689.75)
    assert summary.weighted_value == pytest.approx(15006.0 * 2 + 15006.0 * 0.85 + 1671.75)


@pytest.mark.parametrize("value", [-1, 1.5, "5", None, True])
def test_quantity_setter_rejects_wrong_values(value: object) -> None:
    """Перевіряє від'ємне, дробове, текстове, порожнє та логічне значення кількості."""
    part = OriginalPart("A", "Деталь", 1, 1.0, "П")

    with pytest.raises(ValueError, match="поле quantity"):
        part.quantity = value  # type: ignore[assignment]
    assert part.quantity == 1


@pytest.mark.parametrize("value", [-0.01, float("inf"), float("nan"), "1", True])
def test_price_setter_rejects_wrong_values(value: object) -> None:
    """Перевіряє від'ємну, нескінченну, текстову та логічну ціну."""
    part = OriginalPart("A", "Деталь", 1, 1.0, "П")

    with pytest.raises(ValueError, match="поле price"):
        part.price = value  # type: ignore[assignment]
    assert part.price == 1.0


def test_setters_accept_boundary_values() -> None:
    """Перевіряє нульові значення та перетворення цілої ціни на float."""
    part = ReplacementPart(" A-R ", " Деталь ", 0, 0, " П ")

    assert (part.article, part.name, part.manufacturer) == ("A-R", "Деталь", "П")
    assert part.quantity == 0
    assert isinstance(part.price, float)
    assert part.stock_value() == 0.0


def test_text_representations() -> None:
    """Перевіряє __str__ для читача та __repr__ для діагностики."""
    part = ReplacementPart("OIL-101-R", "Олива моторна", 10, 780.0, "Мотор-Сервіс")

    assert str(part) == "OIL-101-R — Олива моторна (Мотор-Сервіс): 10 шт. × 780.00"
    assert repr(part) == (
        "ReplacementPart(article='OIL-101-R', name='Олива моторна', quantity=10, "
        "price=780.0, manufacturer='Мотор-Сервіс')"
    )


def test_equality_with_other_type_is_false() -> None:
    """Перевіряє, що порівняння з іншим типом не викликає помилку."""
    part = OriginalPart("A", "Деталь", 1, 1.0, "П")

    assert part != "A"
    assert part != ("A", "Деталь", 1, 1.0, "П")


def test_parts_are_not_hashable() -> None:
    """Перевіряє, що змінювана сутність із __eq__ не використовується як ключ."""
    with pytest.raises(TypeError):
        hash(OriginalPart("A", "Деталь", 1, 1.0, "П"))


def test_base_class_requires_subtype_formula() -> None:
    """Перевіряє, що базовий клас не має власної формули stock_value()."""
    with pytest.raises(NotImplementedError):
        Part("A", "Деталь", 1, 1.0, "П").stock_value()


def test_sort_key_orders_by_article_and_name() -> None:
    """Перевіряє ключ впорядкування."""
    parts = [
        OriginalPart("B", "Б", 1, 1.0, "П"),
        ReplacementPart("A-R", "Я", 1, 1.0, "П"),
        OriginalPart("A", "Я", 1, 1.0, "П"),
    ]

    assert [part.article for part in sorted(parts, key=Part.sort_key)] == ["A", "A-R", "B"]


def test_empty_file_gives_empty_report(tmp_path: Path) -> None:
    """Перевіряє порожній вхід через CLI."""
    output = tmp_path / "empty.txt"

    assert main([str(DATA / "empty.csv"), str(output)]) == 0
    report = output.read_text(encoding="utf-8")
    assert "Записів: 0\n" in report
    assert report.endswith("Загальна вартість: 0.00\nОціночна вартість запасу: 0.00\n")


def test_cli_success_on_edge_data(tmp_path: Path) -> None:
    """Перевіряє успішний сценарій CLI на крайових даних."""
    output = tmp_path / "edge.txt"

    assert main([str(DATA / "edge.csv"), str(output)]) == 0
    report = output.read_text(encoding="utf-8")
    assert "Дефіцитні позиції: 2\n- FLT-014-R Фільтр масляний: 0\n" in report
    assert report.endswith("Загальна вартість: 46689.75\nОціночна вартість запасу: 44438.85\n")


def test_cli_error_on_broken_row(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    """Перевіряє помилковий сценарій CLI: код 1, рядок і поле, звіт не створено."""
    output = tmp_path / "broken.txt"

    assert main([str(DATA / "broken.csv"), str(output)]) == 1
    assert capsys.readouterr().err == "Помилка: Рядок 3: поле quantity не може бути від'ємним\n"
    assert not output.exists()
