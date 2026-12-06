"""Тести читання CSV і перетворення рядків на об'єкти."""

from pathlib import Path

import pytest

from kzp_lab06.errors import DataError
from kzp_lab06.loader import create_part, load_records
from kzp_lab06.models import OriginalPart, Part, ReplacementPart

HEADER = "article,name,quantity,price,manufacturer\n"


def write_csv(tmp_path: Path, text: str) -> Path:
    """Записує CSV у тимчасовий каталог і повертає шлях."""
    path = tmp_path / "parts.csv"
    path.write_text(text, encoding="utf-8", newline="")
    return path


def load_text(tmp_path: Path, text: str) -> list[Part]:
    """Читає записи з тексту CSV."""
    return load_records(write_csv(tmp_path, text))


def assert_error(tmp_path: Path, text: str, message: str) -> DataError:
    """Перевіряє повідомлення про помилку та повертає виняток."""
    with pytest.raises(DataError) as error:
        load_text(tmp_path, text)
    assert str(error.value) == message
    return error.value


def test_reads_and_converts_fields(tmp_path: Path) -> None:
    """Перевіряє типи полів, обрізання пробілів і кому в назві."""
    records = load_text(
        tmp_path, HEADER + ' BRK-001 ,"Фільтр, масляний", 12 ,1250.50, АвтоПостач \n'
    )

    assert records == [OriginalPart("BRK-001", "Фільтр, масляний", 12, 1250.5, "АвтоПостач")]
    assert isinstance(records[0].quantity, int)


def test_suffix_selects_subtype(tmp_path: Path) -> None:
    """Перевіряє, що loader обирає підтип за суфіксом -R на межі завантаження."""
    records = load_text(tmp_path, HEADER + "A-1,Д,1,1,П\nA-1-R,Д,1,1,П\nB-2-r,Д,1,1,П\n")

    assert [type(record) for record in records] == [OriginalPart, ReplacementPart, ReplacementPart]


def test_create_part_keeps_values() -> None:
    """Перевіряє factory-функцію без файла."""
    part = create_part(" OIL-101-R ", "Олива", 10, 780.0, "Мотор-Сервіс")

    assert part == ReplacementPart("OIL-101-R", "Олива", 10, 780.0, "Мотор-Сервіс")


def test_column_order_does_not_matter(tmp_path: Path) -> None:
    """Перевіряє, що стовпці можна переставити."""
    text = "manufacturer,price,quantity,name,article\nП,10.0,2,Деталь,A-1\n"

    assert load_text(tmp_path, text)[0].article == "A-1"


def test_header_only_gives_empty_list(tmp_path: Path) -> None:
    """Перевіряє правило для CSV без записів."""
    assert load_text(tmp_path, HEADER) == []


def test_sample_file_is_valid() -> None:
    """Перевіряє приклад даних проєкту."""
    records = load_records(Path(__file__).parent.parent / "data" / "parts.csv")

    assert len(records) == 7


def test_empty_file_is_error(tmp_path: Path) -> None:
    """Перевіряє, що файл без заголовка не вважається порожнім набором."""
    error = assert_error(
        tmp_path,
        "",
        "Некоректний заголовок CSV: очікуються стовпці article,name,quantity,price,manufacturer",
    )
    assert error.__cause__ is None


@pytest.mark.parametrize(
    "header",
    [
        "article,name,quantity,price\n",
        "article,name,quantity,price,manufacturer,extra\n",
        "article,name,quantity,price,price\n",
        "article,name,quantity,price,manufacturer,price\n",
        "Article,name,quantity,price,manufacturer\n",
    ],
)
def test_wrong_header_is_error(tmp_path: Path, header: str) -> None:
    """Перевіряє відсутній, зайвий і повторений стовпці."""
    with pytest.raises(DataError, match="Некоректний заголовок CSV"):
        load_text(tmp_path, header + "A,Д,1,1,П\n")


def test_byte_order_mark_is_not_accepted(tmp_path: Path) -> None:
    """Перевіряє задокументоване обмеження: UTF-8 з BOM не читається."""
    path = tmp_path / "bom.csv"
    path.write_bytes(b"\xef\xbb\xbf" + (HEADER + "A,Д,1,1,П\n").encode("utf-8"))

    with pytest.raises(DataError, match="Некоректний заголовок CSV"):
        load_records(path)


@pytest.mark.parametrize(
    ("row", "message"),
    [
        ("A,Д,x,1,П", "Рядок 2: поле quantity має бути цілим числом"),
        ("A,Д,1.5,1,П", "Рядок 2: поле quantity має бути цілим числом"),
        ("A,Д,1,ціна,П", "Рядок 2: поле price має бути числом"),
        ("A,Д,1,320,00,П", "Рядок 2: зайві значення в рядку"),
        ("A,Д,-1,1,П", "Рядок 2: поле quantity не може бути від'ємним"),
        ("A,Д,1,-0.01,П", "Рядок 2: поле price не може бути від'ємним"),
        ("A,Д,1,nan,П", "Рядок 2: поле price має бути скінченним числом"),
        ("A,Д,1,inf,П", "Рядок 2: поле price має бути скінченним числом"),
        (" ,Д,1,1,П", "Рядок 2: поле article не може бути порожнім"),
        ("A,,1,1,П", "Рядок 2: поле name не може бути порожнім"),
        ("A,Д,1,1,", "Рядок 2: поле manufacturer не може бути порожнім"),
        ("A,Д,1,1", "Рядок 2: бракує значення поля manufacturer"),
        ("A,Д,1,1,П,ЗАЙВЕ", "Рядок 2: зайві значення в рядку"),
    ],
)
def test_wrong_row_names_line_and_field(tmp_path: Path, row: str, message: str) -> None:
    """Перевіряє повідомлення з номером рядка й назвою поля."""
    assert_error(tmp_path, HEADER + row + "\n", message)


def test_number_error_keeps_cause(tmp_path: Path) -> None:
    """Перевіряє, що першопричина зберігається через raise from."""
    error = assert_error(
        tmp_path, HEADER + "A,Д,x,1,П\n", "Рядок 2: поле quantity має бути цілим числом"
    )

    assert isinstance(error.__cause__, ValueError)


def test_model_error_keeps_cause(tmp_path: Path) -> None:
    """Перевіряє, що помилка setter-а стає DataError з номером рядка та причиною."""
    error = assert_error(
        tmp_path,
        HEADER + "A,Д,1,1,П\nB,Д,-1,1,П\n",
        "Рядок 3: поле quantity не може бути від'ємним",
    )

    assert isinstance(error.__cause__, ValueError)


def test_line_number_counts_blank_lines(tmp_path: Path) -> None:
    """Перевіряє, що порожні рядки не зсувають номер у повідомленні."""
    assert_error(
        tmp_path,
        HEADER + "A,Д,1,1,П\n\n\nB,Д,x,1,П\n",
        "Рядок 5: поле quantity має бути цілим числом",
    )


def test_missing_file_keeps_cause(tmp_path: Path) -> None:
    """Перевіряє помилку файлової системи."""
    with pytest.raises(DataError, match="Не вдалося прочитати файл") as error:
        load_records(tmp_path / "missing.csv")

    assert isinstance(error.value.__cause__, FileNotFoundError)


def test_invalid_utf8_is_data_error(tmp_path: Path) -> None:
    """Перевіряє, що хибне кодування не дає traceback."""
    path = tmp_path / "broken.csv"
    path.write_bytes(HEADER.encode("utf-8") + b"A,\xc3\x28,1,1,P\n")

    with pytest.raises(DataError, match="не у кодуванні UTF-8") as error:
        load_records(path)
    assert isinstance(error.value.__cause__, UnicodeDecodeError)
