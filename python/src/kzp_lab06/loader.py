import csv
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


def load_records(path: Path) -> list[Part]:
    """Читає CSV-файл автозапчастин у UTF-8 та перетворює рядки на об'єкти Part."""
    try:
        with path.open("r", encoding="utf-8", newline="") as source:
            reader = csv.DictReader(source)
            fieldnames = reader.fieldnames
            if (
                fieldnames is None
                or len(fieldnames) != len(REQUIRED_FIELDS)
                or set(fieldnames) != set(REQUIRED_FIELDS)
            ):
                raise DataError("Некоректний заголовок CSV")

            records: list[Part] = []
            for row in reader:
                row_number = reader.line_num
                if None in row:
                    raise DataError(f"Рядок {row_number}: зайві значення в рядку")
                if any(row.get(field) is None for field in REQUIRED_FIELDS):
                    raise DataError(f"Рядок {row_number}: відсутні обов'язкові поля")

                try:
                    quantity = int(str(row["quantity"]).strip())
                except ValueError as error:
                    raise DataError(
                        f"Рядок {row_number}: поле quantity має бути цілим числом"
                    ) from error

                try:
                    price = float(str(row["price"]).strip())
                except ValueError as error:
                    raise DataError(
                        f"Рядок {row_number}: поле price має бути числом"
                    ) from error

                try:
                    part = create_part(
                        article=str(row["article"]),
                        name=str(row["name"]),
                        quantity=quantity,
                        price=price,
                        manufacturer=str(row["manufacturer"]),
                    )
                except ValueError as error:
                    raise DataError(f"Рядок {row_number}: {error}") from error

                records.append(part)
            return records
    except UnicodeDecodeError as error:
        raise DataError(f"Файл не у кодуванні UTF-8: {path}") from error
    except OSError as error:
        raise DataError(f"Не вдалося прочитати файл: {path}") from error
