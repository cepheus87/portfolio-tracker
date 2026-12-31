from collections.abc import Callable
from pathlib import Path

import pytest
from openpyxl import Workbook

type SaveWorkbook = Callable[[Workbook], Path]


@pytest.fixture
def reference_workbook() -> Workbook:
    """Made-up spreadsheet with the layout of the real one."""
    workbook = Workbook()
    workbook.remove(workbook.worksheets[0])

    dashboard = workbook.create_sheet("Dashboard")
    # Another table above the accounts, sharing none of the required headers.
    dashboard["E18"] = "Klasa aktywów"
    dashboard["F18"] = "Wartość"
    dashboard["E19"] = "Akcje"
    dashboard["F19"] = 1500
    accounts: list[tuple[object, ...]] = [
        ("Konto", "Wpłaty netto", "Wartość konta", "Otwarte pozycje", "Gotówka"),
        ("Konto A", 1000, 1623.45, 1500, 123.45),
        ("Konto B", 2000, 2010.1, 2000, 10.1),
        ("Konto C", 0, 0, 0, 0),
    ]
    for row, values in enumerate(accounts, start=31):
        for column, value in enumerate(values, start=5):
            dashboard.cell(row, column, value)
    dashboard["I35"] = '=IF(E35="","",1)'
    # Something further below must not be read as an account.
    dashboard["E40"] = "Uwagi"

    portfolio = workbook.create_sheet("Portfolio")
    positions: list[tuple[object, ...]] = [
        (
            "Konto",
            "Ticker",
            "Nazwa",
            "Klasa aktywów",
            "Waluta",
            "Liczba",
            "Średnia Cena zakupu",
            "Koszt PLN",
            "Średni kurs waluty (zakup)",
            "Obecna Wartość PLN",
        ),
        ("Konto A", None, "Gotówka", "Gotówka", "PLN", None, None, None, None, 123.45),
        ("Konto A", "AAA", "Spółka A", "Akcje", "PLN", 10, 50.5, 505, 1, 600),
        ("Konto A", "BBB", "Fundusz B", "ETF", "EUR", 0.1, 100.3, 43.13, 4.3, 45),
        ("Konto B", None, "Gotówka", "Gotówka", "PLN", None, None, None, None, 10.1),
        ("Konto B", "AAA", "Spółka A", "Akcje", "PLN", 3, 51, 153, 1, 180),
        # Formulas that give an empty text, as below the real positions.
        (*[None] * 9, '=IF(B7="","",1)'),
        (*[None] * 9, '=IF(B8="","",1)'),
    ]
    for values in positions:
        portfolio.append(values)

    return workbook


@pytest.fixture
def save_workbook(tmp_path: Path) -> SaveWorkbook:
    def save(workbook: Workbook) -> Path:
        path = tmp_path / "reference.xlsx"
        workbook.save(path)
        return path

    return save
