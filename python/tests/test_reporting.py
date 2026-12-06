"""Тести звіту та командного рядка."""

from pathlib import Path

import pytest

from kzp_lab06.cli import main
from kzp_lab06.loader import load_records
from kzp_lab06.models import OriginalPart, ReplacementPart
from kzp_lab06.reporting import format_report, write_report

PROJECT = Path(__file__).parent.parent
SAMPLE = PROJECT / "data" / "parts.csv"
HEADER = "article,name,quantity,price,manufacturer\n"


def test_report_for_sample_data_matches_saved_example() -> None:
    """Перевіряє повний текст звіту для прикладу даних."""
    expected = (PROJECT / "reports" / "summary.txt").read_text(encoding="utf-8")

    assert format_report(load_records(SAMPLE)) == expected


def test_report_keeps_lab6_lines() -> None:
    """Перевіряє сумісність: звіт ЛР №6 є початком нового звіту без змін."""
    lab6 = (PROJECT / "reports" / "summary_lab6.txt").read_text(encoding="utf-8")
    report = format_report(load_records(SAMPLE))

    assert report.startswith(lab6)
    assert report.removeprefix(lab6) == "Оціночна вартість запасу: 60113.50\n"


def test_report_text() -> None:
    """Перевіряє порядок рядків і форматування чисел."""
    records = [
        ReplacementPart("B-R", "Б", 1, 2.0, "Я"),
        OriginalPart("A", "А", 20, 0.105, "А"),
    ]

    assert format_report(records) == (
        "Звіт: склад автозапчастин\n"
        "Записів: 2\n"
        "Поріг дефіциту: 10\n"
        "Дефіцитні позиції: 1\n"
        "- B-R Б: 1\n"
        "Виробники (2): А, Я\n"
        "Вартість запасу за виробником:\n"
        "- А: 2.10\n"
        "- Я: 2.00\n"
        "Загальна вартість: 4.10\n"
        "Оціночна вартість запасу: 3.80\n"
    )


def test_report_does_not_depend_on_row_order() -> None:
    """Перевіряє детермінований порядок."""
    records = load_records(SAMPLE)

    assert format_report(records) == format_report(list(reversed(records)))


def test_report_for_empty_input() -> None:
    """Перевіряє звіт без записів."""
    assert format_report([]) == (
        "Звіт: склад автозапчастин\n"
        "Записів: 0\n"
        "Поріг дефіциту: 10\n"
        "Дефіцитні позиції: 0\n"
        "Виробники (0): немає\n"
        "Вартість запасу за виробником: немає\n"
        "Загальна вартість: 0.00\n"
        "Оціночна вартість запасу: 0.00\n"
    )


def test_report_with_empty_selection() -> None:
    """Перевіряє порожній результат відбору при порозі 0."""
    report = format_report(load_records(SAMPLE), threshold=0)

    assert "Поріг дефіциту: 0\nДефіцитні позиції: 0\nВиробники (3)" in report


def test_line_breaks_in_name_stay_in_one_line() -> None:
    """Перевіряє, що багаторядкова назва не ламає звіт."""
    records = [OriginalPart("A", "Ремінь\r\n  ГРМ", 1, 1, "П")]

    assert "- A Ремінь ГРМ: 1\n" in format_report(records)


def test_write_report_creates_directory(tmp_path: Path) -> None:
    """Перевіряє запис UTF-8 і створення каталогу."""
    output = tmp_path / "nested" / "report.txt"
    write_report(output, "Готово\nЗвіт\n")

    assert output.read_bytes() == "Готово\nЗвіт\n".encode()


def test_cli_writes_report(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    """Перевіряє успішний запуск і код 0."""
    output = tmp_path / "summary.txt"

    assert main([str(SAMPLE), str(output)]) == 0
    assert output.read_text(encoding="utf-8") == format_report(load_records(SAMPLE))
    assert capsys.readouterr().out == f"Звіт записано: {output}\n"


def test_cli_threshold(tmp_path: Path) -> None:
    """Перевіряє параметр порогу."""
    output = tmp_path / "summary.txt"

    assert main([str(SAMPLE), str(output), "--threshold", "11"]) == 0
    assert "Поріг дефіциту: 11\nДефіцитні позиції: 4\n" in output.read_text(encoding="utf-8")


def test_cli_reports_data_error(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    """Перевіряє ненульовий код і повідомлення для пошкодженого CSV."""
    source = tmp_path / "broken.csv"
    source.write_text(HEADER + "A,Д,x,1,П\n", encoding="utf-8")
    output = tmp_path / "summary.txt"

    assert main([str(source), str(output)]) == 1
    assert capsys.readouterr().err == "Помилка: Рядок 2: поле quantity має бути цілим числом\n"
    assert not output.exists()


def test_cli_reports_missing_file(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    """Перевіряє відсутній вхідний файл."""
    assert main([str(tmp_path / "missing.csv"), str(tmp_path / "out.txt")]) == 1
    assert "Не вдалося прочитати файл" in capsys.readouterr().err


def test_cli_rejects_same_input_and_output(tmp_path: Path) -> None:
    """Перевіряє, що вхідний файл не буде перезаписано."""
    source = tmp_path / "parts.csv"
    source.write_text(HEADER, encoding="utf-8")

    assert main([str(source), str(source)]) == 1
    assert source.read_text(encoding="utf-8") == HEADER


def test_cli_reports_unwritable_output(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    """Перевіряє помилку запису звіту в каталог."""
    assert main([str(SAMPLE), str(tmp_path)]) == 1
    assert "не вдалося записати звіт" in capsys.readouterr().err


def test_cli_requires_arguments() -> None:
    """Перевіряє код 2 для неправильних аргументів."""
    with pytest.raises(SystemExit) as error:
        main([])
    assert error.value.code == 2
    with pytest.raises(SystemExit):
        main([str(SAMPLE), "out.txt", "--threshold", "x"])
