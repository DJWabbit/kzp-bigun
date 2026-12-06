# kzp_lab06 — звіт про склад автозапчастин

Python-пакет лабораторної роботи №6 (варіант №4). Програма читає CSV, перевіряє записи, відбирає дефіцитні позиції, будує множину виробників і вартість запасу за виробником та записує текстовий звіт.

## Вимоги

Python 3.11 або новіший. Усі команди виконуються з теки `python/`.

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -e ".[dev]"
```

У macOS та Ubuntu замість `.venv\Scripts\python` використовується `.venv/bin/python`. Якщо PowerShell не дозволяє активувати середовище, команди можна запускати через `.venv\Scripts\python.exe` без активації.

## Запуск

```powershell
.venv\Scripts\python -m kzp_lab06.cli data\parts.csv reports\summary.txt
.venv\Scripts\python -m kzp_lab06.cli data\parts.csv reports\summary.txt --threshold 5
.venv\Scripts\python -m kzp_lab06.cli ..\data\stock.csv reports\java.txt --from-java
```

Після встановлення пакета доступна команда `kzp-lab06` з тими самими аргументами.

| Код | Значення |
|---|---|
| 0 | звіт записано |
| 1 | помилка даних, файла або однаковий вхідний і вихідний файл |
| 2 | неправильні аргументи командного рядка |

Повідомлення про помилку виводиться в `stderr`.

## Формат CSV

UTF-8 без BOM, роздільник — кома, перший рядок — заголовок:

```text
article,name,quantity,price,manufacturer
FLT-014-R,"Фільтр, масляний",25,320.00,Мотор-Сервіс
```

| Поле | Тип | Правило |
|---|---|---|
| article | str | не порожнє |
| name | str | не порожнє |
| quantity | int | ціле, не від'ємне |
| price | float | скінченне, не від'ємне |
| manufacturer | str | не порожнє |

- Порядок стовпців довільний, кожен має бути рівно один раз.
- Файл лише із заголовком — коректний порожній набір; порожній файл — помилка заголовка.
- Помилка називає номер рядка файла та поле: `Рядок 7: поле price має бути числом`.
- `--from-java` читає CSV, створений Java-частиною (`артикул,виробник,назва,ціна,кількість`), за тими самими правилами.

Приклад даних: [data/parts.csv](data/parts.csv), приклад звіту: [reports/summary.txt](reports/summary.txt).

## Модулі

| Модуль | Призначення |
|---|---|
| `errors.py` | `DataError` |
| `loader.py` | читання CSV і перетворення полів |
| `convert.py` | читання CSV Java-частини |
| `analysis.py` | відбір, множина виробників, агрегати |
| `reporting.py` | текст звіту та запис у файл |
| `cli.py` | аргументи та коди завершення |

## Перевірки

```powershell
.venv\Scripts\python -m pytest
.venv\Scripts\ruff check .
.venv\Scripts\ruff format --check .
.venv\Scripts\python -m build
```

Перевірка wheel у чистому середовищі:

```powershell
python -m venv .venv-wheel
.venv-wheel\Scripts\python -m pip install --no-deps dist\kzp_lab06-0.1.0-py3-none-any.whl
.venv-wheel\Scripts\python -m kzp_lab06.cli data\parts.csv reports\wheel-summary.txt
```
