"""Reference values from the old spreadsheet: the only place that knows its layout."""

import warnings
from collections.abc import Iterable, Sequence
from contextlib import closing
from dataclasses import dataclass
from decimal import Decimal
from pathlib import Path
from typing import Any

from openpyxl import load_workbook
from openpyxl.cell.cell import ERROR_CODES
from openpyxl.utils import get_column_letter

from portfolio_tracker.reference.model import (
    PortfolioSnapshot,
    Position,
    PositionKey,
    ReferenceDataError,
    ValueId,
)

POSITIONS_SHEET = "Portfolio"
ACCOUNTS_SHEET = "Dashboard"

ACCOUNT = "Konto"
TICKER = "Ticker"
ASSET_CLASS = "Klasa aktywów"
CURRENCY = "Waluta"
QUANTITY = "Liczba"
AVERAGE_PRICE = "Średnia Cena zakupu"
COST_PLN = "Koszt PLN"
AVERAGE_RATE = "Średni kurs waluty (zakup)"
CASH = "Gotówka"

# Headers of the number columns with the matching Position fields.
POSITION_NUMBERS = {
    QUANTITY: "quantity",
    COST_PLN: "cost_pln",
    AVERAGE_PRICE: "average_price",
    AVERAGE_RATE: "average_rate",
}
POSITION_HEADERS = (ACCOUNT, TICKER, ASSET_CLASS, CURRENCY, *POSITION_NUMBERS)
ACCOUNT_HEADERS = (ACCOUNT, CASH)


class XlsxReferenceSource:
    def __init__(self, path: Path) -> None:
        self._path = path

    def load(self) -> PortfolioSnapshot:
        sheets = _read_sheets(self._path, (POSITIONS_SHEET, ACCOUNTS_SHEET))
        locations: dict[ValueId, str] = {}
        positions = _read_positions(sheets[POSITIONS_SHEET], locations)
        cash = _read_cash(sheets[ACCOUNTS_SHEET], locations)
        for key in positions:
            if key.account not in cash:
                raise ReferenceDataError(
                    f"Konto pozycji z komórki {locations[key, 'position']} "
                    f"nie występuje w tabeli kont w zakładce {ACCOUNTS_SHEET}."
                )
        return PortfolioSnapshot(positions, cash, locations)


@dataclass(frozen=True)
class _Cell:
    address: str
    value: object = None
    is_error: bool = False

    @property
    def is_empty(self) -> bool:
        return self.value is None or (
            isinstance(self.value, str) and not self.value.strip()
        )

    def text(self) -> str:
        self._require_content()
        if not isinstance(self.value, str):
            raise ReferenceDataError(f"Komórka {self.address} nie zawiera tekstu.")
        return self.value

    def number(self) -> Decimal:
        self._require_content()
        # bool is a subclass of int, but a checkbox is not a number.
        if isinstance(self.value, bool) or not isinstance(self.value, int | float):
            raise ReferenceDataError(f"Komórka {self.address} nie zawiera liczby.")
        # Through str, because Decimal(float) would expose the binary expansion.
        number = Decimal(str(self.value))
        if not number.is_finite():
            raise ReferenceDataError(f"Komórka {self.address} nie zawiera liczby.")
        return number

    def _require_content(self) -> None:
        if self.is_error:
            raise ReferenceDataError(f"Komórka {self.address} zawiera błąd arkusza.")
        if self.is_empty:
            raise ReferenceDataError(f"Komórka {self.address} jest pusta.")


@dataclass(frozen=True)
class _Sheet:
    name: str
    rows: Sequence[Sequence[_Cell]]

    def table(self, headers: Sequence[str]) -> list[dict[str, _Cell]]:
        """Return the rows below the header row, with cells keyed by header."""
        best: dict[str, int] = {}
        header_row = 0
        complete = 0
        for index, row in enumerate(self.rows):
            values = [cell.value for cell in row]
            found = {name: values.index(name) for name in headers if name in values}
            if len(found) == len(headers):
                complete += 1
            if len(found) > len(best):
                best, header_row = found, index
        missing = [name for name in headers if name not in best]
        if missing:
            names = ", ".join(f"„{name}”" for name in missing)
            raise ReferenceDataError(f"W zakładce {self.name} brakuje kolumn: {names}.")
        if complete > 1:
            raise ReferenceDataError(
                f"W zakładce {self.name} jest więcej niż jedna tabela "
                "z wymaganymi kolumnami."
            )
        header_values = [cell.value for cell in self.rows[header_row]]
        repeated = [name for name in headers if header_values.count(name) > 1]
        if repeated:
            names = ", ".join(f"„{name}”" for name in repeated)
            raise ReferenceDataError(
                f"W zakładce {self.name} powtarzają się kolumny: {names}."
            )
        return [
            {name: self._cell(index, column) for name, column in best.items()}
            for index in range(header_row + 1, len(self.rows))
        ]

    def _cell(self, row: int, column: int) -> _Cell:
        cells = self.rows[row]
        if column < len(cells):
            return cells[column]
        return _Cell(_address(self.name, row, column))


def _address(sheet: str, row: int, column: int) -> str:
    return f"{sheet}!{get_column_letter(column + 1)}{row + 1}"


def _read_sheets(path: Path, names: Sequence[str]) -> dict[str, _Sheet]:
    try:
        # openpyxl quotes cell values in its warnings, and no amount may be shown.
        with (
            warnings.catch_warnings(action="ignore"),
            closing(load_workbook(path, read_only=True, data_only=True)) as workbook,
        ):
            sheets = {
                name: _Sheet(name, _read_rows(name, workbook[name].iter_rows()))
                for name in names
                if name in workbook.sheetnames
            }
    except FileNotFoundError as error:
        raise ReferenceDataError(f"Nie ma pliku {path}.") from error
    except OSError as error:
        raise ReferenceDataError(f"Nie można odczytać pliku {path}.") from error
    except Exception as error:
        # openpyxl has no common exception: a damaged file ends with zip, XML, key
        # or value errors, depending on which part is broken.
        raise ReferenceDataError(
            f"Plik {path} nie jest poprawnym plikiem xlsx."
        ) from error
    for name in names:
        if name not in sheets:
            raise ReferenceDataError(f"W pliku brakuje zakładki {name}.")
    return sheets


def _read_rows(sheet: str, rows: Iterable[Iterable[Any]]) -> list[list[_Cell]]:
    return [
        [
            _Cell(
                _address(sheet, row, column),
                cell.value,
                # An error can also be stored as plain text.
                cell.data_type == "e" or cell.value in ERROR_CODES,
            )
            for column, cell in enumerate(cells)
        ]
        for row, cells in enumerate(rows)
    ]


def _read_positions(
    sheet: _Sheet, locations: dict[ValueId, str]
) -> dict[PositionKey, Position]:
    """Return the positions and add their cell addresses to locations."""
    positions: dict[PositionKey, Position] = {}
    for row in sheet.table(POSITION_HEADERS):
        # Cash rows and rows with formulas only. A row that has numbers or another
        # class but no ticker is a damaged position, so it goes on and fails instead
        # of disappearing.
        asset_class = row[ASSET_CLASS]
        if all(row[name].is_empty for name in (TICKER, *POSITION_NUMBERS)) and (
            asset_class.is_empty or asset_class.value == CASH
        ):
            continue
        key = PositionKey(
            account=row[ACCOUNT].text(),
            ticker=row[TICKER].text(),
            asset_class=row[ASSET_CLASS].text(),
            currency=row[CURRENCY].text(),
        )
        if key in positions:
            raise ReferenceDataError(
                f"Komórka {row[TICKER].address} powtarza wcześniejszą pozycję "
                "(to samo konto, ticker, klasa i waluta)."
            )
        positions[key] = Position(
            quantity=row[QUANTITY].number(),
            cost_pln=row[COST_PLN].number(),
            average_price=row[AVERAGE_PRICE].number(),
            average_rate=row[AVERAGE_RATE].number(),
        )
        locations[key, "position"] = row[TICKER].address
        for name, field in POSITION_NUMBERS.items():
            locations[key, field] = row[name].address
    if not positions:
        raise ReferenceDataError(f"W zakładce {sheet.name} nie ma żadnej pozycji.")
    return positions


def _read_cash(sheet: _Sheet, locations: dict[ValueId, str]) -> dict[str, Decimal]:
    """Return the cash and add its cell addresses to locations."""
    cash: dict[str, Decimal] = {}
    rows = sheet.table(ACCOUNT_HEADERS)
    for index, row in enumerate(rows):
        # As with positions, cash without an account name is damage, not the end.
        if row[ACCOUNT].is_empty and row[CASH].is_empty:
            _require_no_accounts(rows[index + 1 :])
            break
        account = row[ACCOUNT].text()
        if account in cash:
            raise ReferenceDataError(
                f"Komórka {row[ACCOUNT].address} powtarza wcześniejsze konto."
            )
        cash[account] = row[CASH].number()
        locations[account, "cash"] = row[CASH].address
    if not cash:
        raise ReferenceDataError(f"W zakładce {sheet.name} nie ma żadnego konta.")
    return cash


def _require_no_accounts(rows: Iterable[dict[str, _Cell]]) -> None:
    """Fail if accounts follow the end of the table, because a row was lost."""
    for row in rows:
        if not row[ACCOUNT].is_empty and isinstance(row[CASH].value, int | float):
            raise ReferenceDataError(
                f"Komórka {row[ACCOUNT].address} zawiera konto "
                "pod pustym wierszem tabeli kont."
            )
