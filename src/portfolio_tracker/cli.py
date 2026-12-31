"""Command line entry point."""

import argparse
import sys
from collections.abc import Sequence
from pathlib import Path

import uvicorn

from portfolio_tracker.reference.model import ReferenceDataError
from portfolio_tracker.reference.xlsx import XlsxReferenceSource
from portfolio_tracker.settings import load_settings
from portfolio_tracker.web import create_app

# Fixed on purpose: the application must not be reachable from other devices.
HOST = "127.0.0.1"
DEFAULT_PORT = 8101

CHECK_REFERENCE = "check-reference"


def main(argv: Sequence[str] | None = None) -> int:
    args = _build_parser().parse_args(argv)
    if args.command == CHECK_REFERENCE:
        return _check_reference(args.path)
    return _serve(args.port)


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="portfolio-tracker",
        description="Uruchamia lokalną aplikację do śledzenia portfela.",
    )
    parser.add_argument(
        "--port",
        type=int,
        default=DEFAULT_PORT,
        help="port lokalnego serwera (domyślnie %(default)s)",
    )
    commands = parser.add_subparsers(dest="command", title="polecenia")
    check_reference = commands.add_parser(
        CHECK_REFERENCE,
        help="sprawdza, czy arkusz nadaje się na wzorzec do porównań",
        description="Sprawdza, czy arkusz nadaje się na wzorzec do porównań.",
    )
    check_reference.add_argument(
        "path", type=Path, metavar="plik.xlsx", help="arkusz pobrany z Google Sheets"
    )
    return parser


def _serve(port: int) -> int:
    settings = load_settings()
    settings.data_dir.mkdir(parents=True, exist_ok=True)
    uvicorn.run(create_app(settings), host=HOST, port=port)
    return 0


def _check_reference(path: Path) -> int:
    try:
        snapshot = XlsxReferenceSource(path).load()
    except ReferenceDataError as error:
        print(
            f"Plik nie nadaje się na wzorzec. {error}\n"
            "Pobierz arkusz ponownie z Google Sheets jako xlsx "
            "i nie zapisuj go w innym programie.",
            file=sys.stderr,
        )
        return 1
    print(
        "Plik nadaje się na wzorzec. "
        f"Pozycje: {len(snapshot.positions)}, konta: {len(snapshot.cash)}."
    )
    return 0
