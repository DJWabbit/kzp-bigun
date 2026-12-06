"""Читання CSV, який експортує Java-частина проєкту (ЛР №5)."""

from pathlib import Path

from .loader import load_records
from .models import Part

# Стовпці Java-експорту та відповідні поля деталі варіанта №4.
JAVA_COLUMNS = {
    "артикул": "article",
    "виробник": "manufacturer",
    "назва": "name",
    "ціна": "price",
    "кількість": "quantity",
}


def load_java_records(path: Path) -> list[Part]:
    """Читає CSV з українськими назвами стовпців і повертає ті самі об'єкти, що й load_records."""
    return load_records(path, JAVA_COLUMNS)
