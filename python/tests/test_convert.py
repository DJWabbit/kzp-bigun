"""Тести читання CSV Java-частини."""

from pathlib import Path

import pytest

from kzp_lab06.cli import main
from kzp_lab06.convert import load_java_records
from kzp_lab06.errors import DataError
from kzp_lab06.loader import load_records
from kzp_lab06.models import OriginalPart, ReplacementPart

JAVA_STOCK = Path(__file__).parent.parent.parent / "data" / "stock.csv"
JAVA_HEADER = "артикул,виробник,назва,ціна,кількість\n"


def test_reads_java_export() -> None:
    """Перевіряє файл, створений Java-експортером, разом із комою, лапками й перенесенням."""
    records = load_java_records(JAVA_STOCK)

    assert [record.article for record in records] == [
        "BRK-001",
        "FLT-014-R",
        "SPK-210",
        "TIM-008",
        "OIL-101-R",
        "AMT-330",
    ]
    assert records[1].name == "Фільтр, масляний"
    assert records[2].name == 'Свічка "Іридій"'
    assert records[3].name == "Ремінь ГРМ\nкомплект"
    assert records[4].manufacturer == "Мотор-Сервіс, Львів"
    assert records[0].quantity == 12
    assert records[0].price == 1250.5
    assert [type(record) for record in records].count(ReplacementPart) == 2
    assert isinstance(records[0], OriginalPart)


def test_java_and_english_files_give_same_records(tmp_path: Path) -> None:
    """Перевіряє, що обидва формати дають однакові записи."""
    java = tmp_path / "java.csv"
    java.write_text(JAVA_HEADER + "A-1,П,Деталь,10.5,3\n", encoding="utf-8")
    english = tmp_path / "parts.csv"
    english.write_text(
        "article,name,quantity,price,manufacturer\nA-1,Деталь,3,10.5,П\n", encoding="utf-8"
    )

    assert load_java_records(java) == load_records(english)


def test_java_file_uses_same_rules(tmp_path: Path) -> None:
    """Перевіряє, що значення перевіряються так само."""
    path = tmp_path / "java.csv"
    path.write_text(JAVA_HEADER + "A-1,П,Деталь,10.5,-3\n", encoding="utf-8")

    with pytest.raises(DataError, match="Рядок 2: поле quantity не може бути від'ємним"):
        load_java_records(path)


def test_english_file_is_not_java_format(tmp_path: Path) -> None:
    """Перевіряє, що формати не підміняють один одного."""
    path = tmp_path / "parts.csv"
    path.write_text("article,name,quantity,price,manufacturer\n", encoding="utf-8")

    with pytest.raises(DataError, match="очікуються стовпці артикул,виробник,назва,ціна,кількість"):
        load_java_records(path)


def test_cli_reads_java_export(tmp_path: Path) -> None:
    """Перевіряє ключ --from-java."""
    output = tmp_path / "java.txt"

    assert main([str(JAVA_STOCK), str(output), "--from-java"]) == 0
    report = output.read_text(encoding="utf-8")
    assert "Записів: 6\n" in report
    assert "- TIM-008 Ремінь ГРМ комплект: 7\n" in report
    assert "Загальна вартість: 61336.00\n" in report
    assert "Оціночна вартість запасу: 58966.00\n" in report


def test_cli_without_flag_rejects_java_export(tmp_path: Path) -> None:
    """Перевіряє, що без ключа файл Java не приймається."""
    assert main([str(JAVA_STOCK), str(tmp_path / "out.txt")]) == 1
