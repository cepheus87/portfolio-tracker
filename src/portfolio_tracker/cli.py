"""Command line entry point."""

import argparse
from collections.abc import Sequence

import uvicorn

from portfolio_tracker.settings import load_settings
from portfolio_tracker.web import create_app

# Fixed on purpose: the application must not be reachable from other devices.
HOST = "127.0.0.1"
DEFAULT_PORT = 8101


def main(argv: Sequence[str] | None = None) -> int:
    args = _build_parser().parse_args(argv)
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
    return parser


def _serve(port: int) -> int:
    settings = load_settings()
    settings.data_dir.mkdir(parents=True, exist_ok=True)
    uvicorn.run(create_app(settings), host=HOST, port=port)
    return 0
