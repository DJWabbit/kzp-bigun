import csv
from pathlib import Path
from .errors import DataError

REQUIRED_FIELDS = {"article", "name", "quantity", "price", "manufacturer"}


def load_records(path: Path) -> list[dict[str, object]]:
    """Читає CSV-файл автозапчастин у UTF-8 та перетворює поля на типізовані записи."""
    try:
        with path.open("r", encoding="utf-8", newline="") as source:
            reader = csv.DictReader(source)
            if reader.fieldnames is None or set(reader.fieldnames) != REQUIRED_FIELDS:
                raise DataError("Некоректний заголовок CSV")

            records: list[dict[str, object]] = []
            for row_number, row in enumerate(reader, start=2):
                try:
                    article = row["article"].strip()
                    name = row["name"].strip()
                    manufacturer = row["manufacturer"].strip()
                    quantity = int(row["quantity"])
                    price = float(row["price"])
                except (AttributeError, KeyError, TypeError, ValueError) as error:
                    raise DataError(f"Рядок {row_number}: некоректне значення поля") from error

                if not article or not name or not manufacturer:
                    raise DataError(f"Рядок {row_number}: текстове поле не може бути порожнім")
                if quantity < 0 or price < 0:
                    raise DataError(
                        f"Рядок {row_number}: кількість і ціна не можуть бути від'ємними"
                    )

                records.append(
                    {
                        "article": article,
                        "name": name,
                        "quantity": quantity,
                        "price": price,
                        "manufacturer": manufacturer,
                    }
                )
            return records
    except OSError as error:
        raise DataError(f"Не вдалося прочитати файл: {path}") from error
