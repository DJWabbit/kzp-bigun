"""Читання CSV, який експортує Java-частина проєкту (ЛР №5)."""

from pathlib import Path

from .loader import read_records

# Стовпці Java-експорту та відповідні поля записів варіанта №4.
JAVA_COLUMNS = {
    "артикул": "article",
    "виробник": "manufacturer",
    "назва": "name",
    "ціна": "price",
    "кількість": "quantity",
}


def load_java_records(path: Path) -> list[dict[str, object]]:
    """Читає CSV з українськими назвами стовпців і повертає ті самі записи, що й load_records."""
    return read_records(path, JAVA_COLUMNS)
