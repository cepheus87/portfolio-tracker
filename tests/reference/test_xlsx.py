import re
from collections.abc import Callable
from decimal import Decimal
from pathlib import Path
from zipfile import ZipFile

import pytest
from openpyxl import Workbook

from portfolio_tracker.reference.model import (
    Position,
    PositionKey,
    ReferenceDataError,
    ReferenceSource,
)
from portfolio_tracker.reference.xlsx import XlsxReferenceSource

type SaveWorkbook = Callable[[Workbook], Path]

POSITION_CELLS = ["A3", "B3", "D3", "E3", "F3", "G3", "H3", "I3"]
NUMBER_CELLS = ["F3", "G3", "H3", "I3"]


def load_error(path: Path) -> str:
    with pytest.raises(ReferenceDataError) as error:
        XlsxReferenceSource(path).load()
    return str(error.value)


def edit_sheets(path: Path, pattern: str, replacement: str) -> None:
    """Change the XML of the sheets, for content that openpyxl cannot write."""
    with ZipFile(path) as archive:
        parts = {name: archive.read(name) for name in archive.namelist()}
    changes = 0
    with ZipFile(path, "w") as archive:
        for name, content in parts.items():
            if name.startswith("xl/worksheets/"):
                text, count = re.subn(pattern, replacement, content.decode())
                content = text.encode()
                changes += count
            archive.writestr(name, content)
    assert changes > 0


def store_result(path: Path, cell: str, data_type: str, result: str) -> None:
    """Store the result of a formula, as a spreadsheet program does."""
    edit_sheets(
        path,
        rf'<c r="{cell}"><f>(.*?)</f><v ?/>',
        rf'<c r="{cell}" t="{data_type}"><f>\1</f><v>{result}</v>',
    )


def test_reads_positions_and_cash(
    reference_workbook: Workbook, save_workbook: SaveWorkbook
) -> None:
    source: ReferenceSource = XlsxReferenceSource(save_workbook(reference_workbook))

    snapshot = source.load()

    assert snapshot.positions == {
        PositionKey("Konto A", "AAA", "Akcje", "PLN"): Position(
            quantity=Decimal("10"),
            cost_pln=Decimal("505"),
            average_price=Decimal("50.5"),
            average_rate=Decimal("1"),
        ),
        PositionKey("Konto A", "BBB", "ETF", "EUR"): Position(
            quantity=Decimal("0.1"),
            cost_pln=Decimal("43.13"),
            average_price=Decimal("100.3"),
            average_rate=Decimal("4.3"),
        ),
        PositionKey("Konto B", "AAA", "Akcje", "PLN"): Position(
            quantity=Decimal("3"),
            cost_pln=Decimal("153"),
            average_price=Decimal("51"),
            average_rate=Decimal("1"),
        ),
    }
    assert snapshot.cash == {
        "Konto A": Decimal("123.45"),
        "Konto B": Decimal("10.1"),
        "Konto C": Decimal("0"),
    }


def test_remembers_the_cell_of_each_value(
    reference_workbook: Workbook, save_workbook: SaveWorkbook
) -> None:
    snapshot = XlsxReferenceSource(save_workbook(reference_workbook)).load()

    key = PositionKey("Konto B", "AAA", "Akcje", "PLN")
    assert {
        value_id: cell
        for value_id, cell in snapshot.locations.items()
        if value_id[0] in (key, "Konto C")
    } == {
        (key, "position"): "Portfolio!B6",
        (key, "quantity"): "Portfolio!F6",
        (key, "average_price"): "Portfolio!G6",
        (key, "cost_pln"): "Portfolio!H6",
        (key, "average_rate"): "Portfolio!I6",
        ("Konto C", "cash"): "Dashboard!I34",
    }


def test_columns_are_found_by_header(
    reference_workbook: Workbook, save_workbook: SaveWorkbook
) -> None:
    expected = XlsxReferenceSource(save_workbook(reference_workbook)).load()
    reference_workbook["Portfolio"].insert_cols(1, 2)
    reference_workbook["Portfolio"].insert_rows(1)
    reference_workbook["Dashboard"].insert_cols(7)
    reference_workbook["Dashboard"].insert_rows(1, 3)

    assert XlsxReferenceSource(save_workbook(reference_workbook)).load() == expected


def test_other_tables_with_some_of_the_headers_are_ignored(
    reference_workbook: Workbook, save_workbook: SaveWorkbook
) -> None:
    expected = XlsxReferenceSource(save_workbook(reference_workbook)).load()
    dashboard = reference_workbook["Dashboard"]
    for row in (25, 42):
        dashboard.cell(row, 5, "Konto")
        dashboard.cell(row, 6, "Uwagi")
        dashboard.cell(row + 1, 5, "Konto A")
        dashboard.cell(row + 1, 6, "Zmyślona uwaga")
    portfolio = reference_workbook["Portfolio"]
    portfolio.insert_rows(1, 3)
    portfolio["B1"] = "Konto"
    portfolio["C1"] = "Waluta"
    portfolio["B2"] = "Konto A"
    portfolio["C2"] = "PLN"

    assert XlsxReferenceSource(save_workbook(reference_workbook)).load() == expected


def test_reads_stored_results_of_formulas(
    reference_workbook: Workbook, save_workbook: SaveWorkbook
) -> None:
    expected = XlsxReferenceSource(save_workbook(reference_workbook)).load()
    reference_workbook["Portfolio"]["H3"] = "=F3*G3"
    reference_workbook["Portfolio"]["H7"] = '=IF(B7="","",1)'
    path = save_workbook(reference_workbook)
    store_result(path, "H3", "n", "505.0")
    # Empty texts below the last position and the last account.
    store_result(path, "H7", "str", "")
    store_result(path, "I35", "str", "")

    assert XlsxReferenceSource(path).load() == expected


def test_stored_error_of_formula(
    reference_workbook: Workbook, save_workbook: SaveWorkbook
) -> None:
    reference_workbook["Portfolio"]["H3"] = "=F3/0"
    path = save_workbook(reference_workbook)
    store_result(path, "H3", "e", "#DIV/0!")

    assert load_error(path) == "Komórka Portfolio!H3 zawiera błąd arkusza."


def test_rows_of_different_length(
    reference_workbook: Workbook, save_workbook: SaveWorkbook
) -> None:
    """Google Sheets does not store the sheet dimensions, so rows are not padded."""
    expected = XlsxReferenceSource(save_workbook(reference_workbook)).load()
    # A row that ends before the number columns and is not a position.
    reference_workbook["Portfolio"]["A9"] = "Uwagi"
    path = save_workbook(reference_workbook)
    edit_sheets(path, r"<dimension [^>]*>", "")

    assert XlsxReferenceSource(path).load() == expected


def test_missing_cells_at_the_end_of_a_row(
    reference_workbook: Workbook, save_workbook: SaveWorkbook
) -> None:
    reference_workbook["Portfolio"]["I3"] = None
    reference_workbook["Portfolio"]["J3"] = None
    path = save_workbook(reference_workbook)
    edit_sheets(path, r"<dimension [^>]*>", "")

    assert load_error(path) == "Komórka Portfolio!I3 jest pusta."


def test_file_is_not_changed(
    reference_workbook: Workbook, save_workbook: SaveWorkbook
) -> None:
    path = save_workbook(reference_workbook)
    before = path.read_bytes()

    XlsxReferenceSource(path).load()

    assert path.read_bytes() == before


def test_missing_file(tmp_path: Path) -> None:
    assert "Nie ma pliku" in load_error(tmp_path / "missing.xlsx")


def test_directory_instead_of_file(tmp_path: Path) -> None:
    path = tmp_path / "directory.xlsx"
    path.mkdir()

    assert "Nie można odczytać pliku" in load_error(path)


@pytest.mark.parametrize("name", ["reference.xlsx", "reference.ods"])
def test_file_that_is_not_xlsx(tmp_path: Path, name: str) -> None:
    path = tmp_path / name
    path.write_text("zmyślona treść", encoding="utf-8")

    assert "nie jest poprawnym plikiem xlsx" in load_error(path)


def test_truncated_xlsx(
    reference_workbook: Workbook, save_workbook: SaveWorkbook
) -> None:
    path = save_workbook(reference_workbook)
    path.write_bytes(path.read_bytes()[:-200])

    assert "nie jest poprawnym plikiem xlsx" in load_error(path)


@pytest.mark.parametrize("sheet", ["Portfolio", "Dashboard"])
def test_missing_sheet(
    reference_workbook: Workbook, save_workbook: SaveWorkbook, sheet: str
) -> None:
    reference_workbook.remove(reference_workbook[sheet])

    assert f"brakuje zakładki {sheet}" in load_error(save_workbook(reference_workbook))


@pytest.mark.parametrize(
    ("sheet", "cell"),
    [
        *[("Portfolio", f"{column}1") for column in "ABDEFGHI"],
        ("Dashboard", "E31"),
        ("Dashboard", "I31"),
    ],
)
def test_missing_header(
    reference_workbook: Workbook, save_workbook: SaveWorkbook, sheet: str, cell: str
) -> None:
    header = reference_workbook[sheet][cell].value
    reference_workbook[sheet][cell] = "Inna kolumna"

    message = load_error(save_workbook(reference_workbook))

    assert message == f"W zakładce {sheet} brakuje kolumn: „{header}”."


@pytest.mark.parametrize(
    ("sheet", "cell"),
    [
        *[("Portfolio", cell) for cell in POSITION_CELLS],
        ("Dashboard", "E33"),
        ("Dashboard", "I33"),
    ],
)
@pytest.mark.parametrize(
    ("value", "problem"),
    [(None, "jest pusta"), ("  ", "jest pusta"), ("#N/A", "zawiera błąd arkusza")],
)
def test_empty_or_error_cell(
    reference_workbook: Workbook,
    save_workbook: SaveWorkbook,
    sheet: str,
    cell: str,
    value: str | None,
    problem: str,
) -> None:
    reference_workbook[sheet][cell] = value

    message = load_error(save_workbook(reference_workbook))

    assert message == f"Komórka {sheet}!{cell} {problem}."


@pytest.mark.parametrize(
    ("sheet", "cell"),
    [*[("Portfolio", cell) for cell in NUMBER_CELLS], ("Dashboard", "I33")],
)
@pytest.mark.parametrize("value", ["1 234,56 zł", "77", True])
def test_other_content_instead_of_number(
    reference_workbook: Workbook,
    save_workbook: SaveWorkbook,
    sheet: str,
    cell: str,
    value: str | bool,
) -> None:
    reference_workbook[sheet][cell] = value

    message = load_error(save_workbook(reference_workbook))

    # The whole message is compared, so it cannot reveal the content of the cell.
    assert message == f"Komórka {sheet}!{cell} nie zawiera liczby."


def test_amount_formatted_as_date_is_not_revealed(
    reference_workbook: Workbook,
    save_workbook: SaveWorkbook,
    recwarn: pytest.WarningsRecorder,
) -> None:
    """openpyxl warns about a number too large for a date and quotes the number."""
    expected = XlsxReferenceSource(save_workbook(reference_workbook)).load()
    portfolio = reference_workbook["Portfolio"]
    # J is not a required column, so the file is still correct.
    portfolio["J3"] = 3123456.78
    portfolio["J3"].number_format = "yyyy-mm-dd"

    assert XlsxReferenceSource(save_workbook(reference_workbook)).load() == expected

    portfolio["H3"] = 3123456.78
    portfolio["H3"].number_format = "yyyy-mm-dd"

    message = load_error(save_workbook(reference_workbook))

    assert message == "Komórka Portfolio!H3 zawiera błąd arkusza."
    assert recwarn.list == []


def test_infinite_number(
    reference_workbook: Workbook, save_workbook: SaveWorkbook
) -> None:
    reference_workbook["Portfolio"]["H3"] = "=F3*G3"
    path = save_workbook(reference_workbook)
    store_result(path, "H3", "n", "1E999")

    assert load_error(path) == "Komórka Portfolio!H3 nie zawiera liczby."


def test_error_stored_as_text(
    reference_workbook: Workbook, save_workbook: SaveWorkbook
) -> None:
    reference_workbook["Portfolio"]["B3"] = "=B4"
    path = save_workbook(reference_workbook)
    store_result(path, "B3", "str", "#N/A")

    assert load_error(path) == "Komórka Portfolio!B3 zawiera błąd arkusza."


def test_position_without_ticker_and_numbers(
    reference_workbook: Workbook, save_workbook: SaveWorkbook
) -> None:
    for column in "BFGHI":
        reference_workbook["Portfolio"][f"{column}6"] = None

    message = load_error(save_workbook(reference_workbook))

    assert message == "Komórka Portfolio!B6 jest pusta."


@pytest.mark.parametrize("row", [5, 45])
def test_second_table_with_all_headers(
    reference_workbook: Workbook, save_workbook: SaveWorkbook, row: int
) -> None:
    reference_workbook["Dashboard"].cell(row, 5, "Konto")
    reference_workbook["Dashboard"].cell(row, 6, "Gotówka")

    message = load_error(save_workbook(reference_workbook))

    assert message == (
        "W zakładce Dashboard jest więcej niż jedna tabela z wymaganymi kolumnami."
    )


def test_repeated_header(
    reference_workbook: Workbook, save_workbook: SaveWorkbook
) -> None:
    reference_workbook["Portfolio"]["K1"] = "Koszt PLN"

    message = load_error(save_workbook(reference_workbook))

    assert message == "W zakładce Portfolio powtarzają się kolumny: „Koszt PLN”."


def test_number_instead_of_text(
    reference_workbook: Workbook, save_workbook: SaveWorkbook
) -> None:
    reference_workbook["Portfolio"]["B3"] = 700

    message = load_error(save_workbook(reference_workbook))

    assert message == "Komórka Portfolio!B3 nie zawiera tekstu."


def test_repeated_position(
    reference_workbook: Workbook, save_workbook: SaveWorkbook
) -> None:
    reference_workbook["Portfolio"]["A6"] = "Konto A"

    message = load_error(save_workbook(reference_workbook))

    assert "Portfolio!B6 powtarza wcześniejszą pozycję" in message


def test_repeated_account(
    reference_workbook: Workbook, save_workbook: SaveWorkbook
) -> None:
    reference_workbook["Dashboard"]["E34"] = "Konto A"

    message = load_error(save_workbook(reference_workbook))

    assert "Dashboard!E34 powtarza wcześniejsze konto" in message


def test_account_below_an_empty_row(
    reference_workbook: Workbook, save_workbook: SaveWorkbook
) -> None:
    # Account B loses its name and cash, but account C is still below it.
    reference_workbook["Dashboard"]["E33"] = None
    reference_workbook["Dashboard"]["I33"] = None

    message = load_error(save_workbook(reference_workbook))

    assert message == (
        "Komórka Dashboard!E34 zawiera konto pod pustym wierszem tabeli kont."
    )


@pytest.mark.parametrize("name", ["Konto X", "Konto B "])
def test_position_on_an_account_without_cash(
    reference_workbook: Workbook, save_workbook: SaveWorkbook, name: str
) -> None:
    reference_workbook["Dashboard"]["E33"] = name

    message = load_error(save_workbook(reference_workbook))

    assert message == (
        "Konto pozycji z komórki Portfolio!B6 "
        "nie występuje w tabeli kont w zakładce Dashboard."
    )


def test_no_positions(
    reference_workbook: Workbook, save_workbook: SaveWorkbook
) -> None:
    reference_workbook["Portfolio"].delete_rows(3, 2)
    reference_workbook["Portfolio"].delete_rows(4)

    message = load_error(save_workbook(reference_workbook))

    assert message == "W zakładce Portfolio nie ma żadnej pozycji."


def test_no_accounts(reference_workbook: Workbook, save_workbook: SaveWorkbook) -> None:
    reference_workbook["Dashboard"].delete_rows(32, 3)

    message = load_error(save_workbook(reference_workbook))

    assert message == "W zakładce Dashboard nie ma żadnego konta."
