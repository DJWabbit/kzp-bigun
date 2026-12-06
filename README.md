# Кросплатформні засоби програмування

* **Студент:** Бігун Ілля
* **Пошта:** Illia.Bihun.KI.2024@lpnu.ua
* **Рівень:** 2
* **Варіант №4:** Склад автозапчастин
* **Викладач:** Максим Олексів


# Лабораторна робота №7 — об'єктна модель складу (Python)

Python-пакет `kzp_lab06` у теці [python/](python/README.md) перетворює рядки CSV на об'єкти `OriginalPart` і `ReplacementPart` (базовий клас `Part`), відбирає дефіцитні позиції, рахує вартість запасу за виробником і записує текстовий звіт. Формат звіту ЛР №6 збережено; останній рядок містить оціночну вартість запасу, яку кожен підтип обчислює методом `stock_value()` зі своїм коефіцієнтом (1.0 або 0.85). Пакет перевіряється pytest і ruff та збирається у wheel.

```powershell
cd python
python -m venv .venv
.venv\Scripts\python -m pip install -e ".[dev]"
.venv\Scripts\python -m kzp_lab06.cli data\parts.csv reports\summary.txt
```

Модель, формат CSV, коди завершення, ключі `--threshold` і `--from-java` та команди перевірок описано в [python/README.md](python/README.md). Звіт до роботи — [REPORT.md](REPORT.md).

## Java-частина (ЛР №1–5)

Maven-проєкт у корені репозиторію: облік складу, ієрархія деталей, запити Stream API та CSV-експорт. Потрібен JDK 21.

```powershell
.\mvnw.cmd clean verify
java -jar target/kzp-bigun-1.0.0.jar --help
java -jar target/kzp-bigun-1.0.0.jar --export target/stock.csv
```

Дані: [data/input.csv](data/input.csv), [data/queries.csv](data/queries.csv), [data/stock.csv](data/stock.csv). CSV, створений ключем `--export`, Python-пакет читає з ключем `--from-java`, наприклад `../data/stock.csv`.
