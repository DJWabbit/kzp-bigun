"""Читання CSV-файла автозапчастин і перетворення рядків на об'єкти моделі."""

import csv
from collections.abc import Mapping
from pathlib import Path

from .errors import DataError
from .models import OriginalPart, Part, ReplacementPart

REQUIRED_FIELDS = ("article", "name", "quantity", "price", "manufacturer")


def create_part(
    article: str,
    name: str,
    quantity: int,
    price: float,
    manufacturer: str,
) -> Part:
    """Створює OriginalPart або ReplacementPart за суфіксом артикулу -R."""
    normalized_article = article.strip()
    if normalized_article.upper().endswith("-R"):
        return ReplacementPart(normalized_article, name, quantity, price, manufacturer)
    return OriginalPart(normalized_article, name, quantity, price, manufacturer)


def load_records(path: Path, columns: Mapping[str, str] | None = None) -> list[Part]:
    """Читає CSV-файл автозапчастин у UTF-8 та перетворює рядки на об'єкти Part.

    ``columns`` зіставляє назви стовпців CSV з полями деталі; без нього очікуються
    стовпці ``REQUIRED_FIELDS``. Номер рядка в помилці – фізичний рядок файла.
    """
    mapping = dict(columns) if columns is not None else {field: field for field in REQUIRED_FIELDS}
    try:
        with path.open("r", encoding="utf-8", newline="") as source:
            reader = csv.DictReader(source)
            fieldnames = reader.fieldnames
            if (
                fieldnames is None
                or len(fieldnames) != len(mapping)
                or set(fieldnames) != set(mapping)
            ):
                expected = ",".join(mapping)
                raise DataError(f"Некоректний заголовок CSV: очікуються стовпці {expected}")

            records: list[Part] = []
            for row in reader:
                row_number = reader.line_num
                if None in row:
                    raise DataError(f"Рядок {row_number}: зайві значення в рядку")
                missing = [field for column, field in mapping.items() if row.get(column) is None]
                if missing:
                    raise DataError(f"Рядок {row_number}: бракує значення поля {missing[0]}")
                values = {field: str(row[column]) for column, field in mapping.items()}

                try:
                    quantity = int(values["quantity"].strip())
                except ValueError as error:
                    raise DataError(
                        f"Рядок {row_number}: поле quantity має бути цілим числом"
                    ) from error

                try:
                    price = float(values["price"].strip())
                except ValueError as error:
                    raise DataError(f"Рядок {row_number}: поле price має бути числом") from error

                try:
                    part = create_part(
                        article=values["article"],
                        name=values["name"],
                        quantity=quantity,
                        price=price,
                        manufacturer=values["manufacturer"],
                    )
                except ValueError as error:
                    raise DataError(f"Рядок {row_number}: {error}") from error

                records.append(part)
            return records
    except UnicodeDecodeError as error:
        raise DataError(f"Файл не у кодуванні UTF-8: {path}") from error
    except OSError as error:
        raise DataError(f"Не вдалося прочитати файл: {path}") from error
