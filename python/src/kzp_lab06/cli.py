"""Командний рядок: читає CSV, формує звіт і записує його у файл."""

import argparse
import sys
from pathlib import Path

from .convert import load_java_records
from .errors import DataError
from .loader import load_records
from .reporting import format_report, write_report


def parse_args(argv: list[str] | None) -> argparse.Namespace:
    """Розбирає аргументи командного рядка."""
    parser = argparse.ArgumentParser(
        prog="kzp-lab06", description="Звіт про склад автозапчастин із CSV-файла."
    )
    parser.add_argument("input", type=Path, help="вхідний CSV-файл")
    parser.add_argument("output", type=Path, help="файл звіту")
    parser.add_argument(
        "--threshold", type=int, default=10, help="поріг дефіциту залишку (типово 10)"
    )
    parser.add_argument(
        "--from-java",
        action="store_true",
        help="читати CSV Java-частини з українськими назвами стовпців",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    """Запускає програму та повертає код завершення: 0 – успіх, 1 – помилка даних або файла."""
    # Консоль Windows може мати інше кодування, тому UTF-8 задається явно.
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    args = parse_args(argv)
    if args.input.resolve() == args.output.resolve():
        print("Помилка: вхідний і вихідний файли мають відрізнятися", file=sys.stderr)
        return 1
    try:
        reader = load_java_records if args.from_java else load_records
        records = reader(args.input)
        write_report(args.output, format_report(records, threshold=args.threshold))
    except DataError as error:
        print(f"Помилка: {error}", file=sys.stderr)
        return 1
    except OSError as error:
        print(f"Помилка: не вдалося записати звіт {args.output}: {error.strerror}", file=sys.stderr)
        return 1
    print(f"Звіт записано: {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
