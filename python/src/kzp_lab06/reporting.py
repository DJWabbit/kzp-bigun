"""Формування та запис текстового звіту про склад."""

from collections.abc import Sequence
from pathlib import Path

from .analysis import summarize_stock
from .models import Part

NONE = "немає"


def format_report(parts: Sequence[Part], threshold: int = 10) -> str:
    """Формує детермінований звіт: дефіцитні позиції, виробники та вартість запасу.

    Рядки до «Загальна вартість» збігаються зі звітом ЛР №6; останній рядок містить
    оціночну вартість запасу, обчислену поліморфним методом ``stock_value()``.
    """
    summary = summarize_stock(parts, threshold=threshold)
    lines = [
        "Звіт: склад автозапчастин",
        f"Записів: {summary.total_records}",
        f"Поріг дефіциту: {summary.threshold}",
        f"Дефіцитні позиції: {len(summary.deficit_parts)}",
    ]
    # deficit_parts уже впорядковано за артикулом, тому звіт не залежить від порядку CSV.
    lines += [
        f"- {part.article} {one_line(part.name)}: {part.quantity}" for part in summary.deficit_parts
    ]
    manufacturers = ", ".join(summary.manufacturers) or NONE
    lines.append(f"Виробники ({len(summary.manufacturers)}): {manufacturers}")
    if summary.value_by_manufacturer:
        lines.append("Вартість запасу за виробником:")
        lines += [f"- {name}: {value:.2f}" for name, value in summary.value_by_manufacturer]
    else:
        lines.append(f"Вартість запасу за виробником: {NONE}")
    lines.append(f"Загальна вартість: {summary.total_value:.2f}")
    lines.append(f"Оціночна вартість запасу: {summary.weighted_value:.2f}")
    return "\n".join(lines) + "\n"


def one_line(text: object) -> str:
    """Замінює перенесення рядків і повторні пробіли одним пробілом."""
    return " ".join(str(text).split())


def write_report(path: Path, text: str) -> None:
    """Записує звіт у файл UTF-8 і створює каталог, якщо його немає."""
    path.parent.mkdir(parents=True, exist_ok=True)
    # with гарантує закриття файла навіть у разі помилки запису.
    with path.open("w", encoding="utf-8", newline="\n") as target:
        target.write(text)
