"""Читання CSV-файла автозапчастин і перетворення рядків на типізовані записи."""

import csv
import math
from pathlib import Path

from .errors import DataError

# Кортеж задає сталий порядок стовпців у повідомленнях.
REQUIRED_FIELDS = ("article", "name", "quantity", "price", "manufacturer")
TEXT_FIELDS = ("article", "name", "manufacturer")


def load_records(path: Path) -> list[dict[str, object]]:
    """Читає CSV-файл автозапчастин у UTF-8 та перетворює поля на типізовані записи."""
    return read_records(path, {field: field for field in REQUIRED_FIELDS})


def read_records(path: Path, columns: dict[str, str]) -> list[dict[str, object]]:
    """Читає CSV, у якому стовпці відповідають полям запису за словником ``columns``.

    Номер рядка в помилці – це фізичний рядок файла, на якому закінчується запис.
    """
    try:
        with path.open("r", encoding="utf-8", newline="") as source:
            reader = csv.DictReader(source)
            check_header(reader.fieldnames, columns)
            records: list[dict[str, object]] = []
            for row in reader:
                # line_num враховує порожні рядки, які DictReader пропускає.
                values = {field: row[column] for column, field in columns.items()}
                records.append(parse_row(values, reader.line_num, None in row))
            return records
    except UnicodeDecodeError as error:
        raise DataError(f"Файл {path} не є коректним UTF-8") from error
    except OSError as error:
        raise DataError(f"Не вдалося прочитати файл: {path}") from error


def check_header(fieldnames: list[str] | None, columns: dict[str, str]) -> None:
    """Перевіряє, що заголовок містить кожен очікуваний стовпець рівно один раз."""
    if fieldnames is None or sorted(fieldnames) != sorted(columns):
        expected = ",".join(columns)
        raise DataError(f"Некоректний заголовок CSV: очікуються стовпці {expected}")


def parse_row(values: dict[str, str | None], line: int, extra: bool) -> dict[str, object]:
    """Перевіряє значення одного рядка та перетворює числові поля."""
    if extra:
        raise DataError(f"Рядок {line}: зайві значення")
    missing = [field for field, value in values.items() if value is None]
    if missing:
        raise DataError(f"Рядок {line}: бракує значення поля {missing[0]}")
    texts = {field: str(values[field]).strip() for field in TEXT_FIELDS}
    for field, text in texts.items():
        if not text:
            raise DataError(f"Рядок {line}: поле {field} не може бути порожнім")
    return {
        "article": texts["article"],
        "name": texts["name"],
        "quantity": parse_number(values, "quantity", int, line),
        "price": parse_number(values, "price", float, line),
        "manufacturer": texts["manufacturer"],
    }


def parse_number(values: dict[str, str | None], field: str, kind: type, line: int) -> int | float:
    """Перетворює поле на невід'ємне скінченне число заданого типу."""
    try:
        number = kind(str(values[field]))
    except ValueError as error:
        description = "цілим числом" if kind is int else "числом"
        raise DataError(f"Рядок {line}: поле {field} має бути {description}") from error
    if not math.isfinite(number):
        raise DataError(f"Рядок {line}: поле {field} має бути скінченним числом")
    if number < 0:
        raise DataError(f"Рядок {line}: поле {field} не може бути від'ємним")
    return number
