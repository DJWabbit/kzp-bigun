"""Формування та запис текстового звіту про склад."""

from pathlib import Path

from .analysis import summarize_stock

NONE = "немає"


def format_report(records: list[dict[str, object]], threshold: int = 10) -> str:
    """Формує детермінований звіт: дефіцитні позиції, виробники та вартість запасу."""
    summary = summarize_stock(records, threshold=threshold)
    # Сортування робить звіт незалежним від порядку рядків у CSV.
    deficit = sorted(summary["deficit_parts"], key=lambda record: str(record["article"]))
    manufacturers = sorted(summary["manufacturers"])
    values = summary["value_by_manufacturer"]
    lines = [
        "Звіт: склад автозапчастин",
        f"Записів: {summary['total_records']}",
        f"Поріг дефіциту: {threshold}",
        f"Дефіцитні позиції: {len(deficit)}",
    ]
    lines += [
        f"- {record['article']} {one_line(record['name'])}: {record['quantity']}"
        for record in deficit
    ]
    lines.append(f"Виробники ({len(manufacturers)}): {', '.join(manufacturers) or NONE}")
    if values:
        lines.append("Вартість запасу за виробником:")
        lines += [f"- {name}: {value:.2f}" for name, value in values.items()]
    else:
        lines.append(f"Вартість запасу за виробником: {NONE}")
    lines.append(f"Загальна вартість: {summary['total_value']:.2f}")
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
