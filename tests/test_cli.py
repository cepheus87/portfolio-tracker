from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

import pytest
import uvicorn
from fastapi import FastAPI
from openpyxl import Workbook

from portfolio_tracker.cli import main
from portfolio_tracker.settings import DATA_DIR_VARIABLE

type SaveWorkbook = Callable[[Workbook], Path]


@dataclass(frozen=True)
class ServerRun:
    host: str
    port: int
    data_dir_existed: bool


@pytest.fixture
def data_dir(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    path = tmp_path / "private" / "data"
    monkeypatch.setenv(DATA_DIR_VARIABLE, str(path))
    return path


@pytest.fixture
def server_runs(data_dir: Path, monkeypatch: pytest.MonkeyPatch) -> list[ServerRun]:
    """Replace the real server and record how it was started."""
    runs: list[ServerRun] = []

    def fake_run(app: FastAPI, *, host: str, port: int) -> None:
        runs.append(ServerRun(host, port, data_dir.is_dir()))

    monkeypatch.setattr(uvicorn, "run", fake_run)
    return runs


def test_starts_local_server_on_default_port(server_runs: list[ServerRun]) -> None:
    assert main([]) == 0

    assert server_runs == [ServerRun("127.0.0.1", 8101, data_dir_existed=True)]


def test_port_can_be_changed(server_runs: list[ServerRun]) -> None:
    assert main(["--port", "8123"]) == 0

    assert server_runs == [ServerRun("127.0.0.1", 8123, data_dir_existed=True)]


def test_existing_data_dir_is_kept(
    server_runs: list[ServerRun], data_dir: Path
) -> None:
    data_dir.mkdir(parents=True)
    existing = data_dir / "existing.txt"
    existing.write_text("zmyślona treść", encoding="utf-8")

    assert main([]) == 0

    assert existing.read_text(encoding="utf-8") == "zmyślona treść"


def test_address_cannot_be_changed(
    server_runs: list[ServerRun], data_dir: Path
) -> None:
    with pytest.raises(SystemExit) as error:
        main(["--host", "0.0.0.0"])

    assert error.value.code == 2
    assert server_runs == []
    assert not data_dir.exists()


def test_new_data_dir_is_closed_to_other_users(
    server_runs: list[ServerRun], data_dir: Path
) -> None:
    assert main([]) == 0

    assert data_dir.stat().st_mode & 0o077 == 0


@pytest.mark.parametrize("port", ["0", "65536", "-1", "abc"])
def test_wrong_port_is_rejected(
    server_runs: list[ServerRun],
    data_dir: Path,
    port: str,
    capsys: pytest.CaptureFixture[str],
) -> None:
    with pytest.raises(SystemExit) as error:
        main(["--port", port])

    assert error.value.code == 2
    assert "port musi być liczbą od 1 do 65535" in capsys.readouterr().err
    assert server_runs == []
    assert not data_dir.exists()


def test_file_instead_of_data_dir(
    server_runs: list[ServerRun], data_dir: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    data_dir.parent.mkdir()
    data_dir.write_text("zmyślona treść", encoding="utf-8")

    assert main([]) == 1

    message = capsys.readouterr().err
    assert str(data_dir) in message
    assert DATA_DIR_VARIABLE in message
    assert server_runs == []
    assert data_dir.read_text(encoding="utf-8") == "zmyślona treść"


def test_data_dir_of_unknown_user(
    server_runs: list[ServerRun],
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    monkeypatch.setenv(DATA_DIR_VARIABLE, "~no-such-user-x/data")

    assert main([]) == 1

    assert DATA_DIR_VARIABLE in capsys.readouterr().err
    assert server_runs == []


def test_check_reference_accepts_correct_file(
    server_runs: list[ServerRun],
    data_dir: Path,
    reference_workbook: Workbook,
    save_workbook: SaveWorkbook,
    capsys: pytest.CaptureFixture[str],
) -> None:
    path = save_workbook(reference_workbook)

    assert main(["check-reference", str(path)]) == 0

    # The whole output is compared, so it cannot reveal any amount.
    output = capsys.readouterr()
    assert output.out == "Plik nadaje się na wzorzec. Pozycje: 3, konta: 3.\n"
    assert output.err == ""
    assert server_runs == []
    assert not data_dir.exists()


def test_check_reference_rejects_damaged_file(
    server_runs: list[ServerRun],
    reference_workbook: Workbook,
    save_workbook: SaveWorkbook,
    capsys: pytest.CaptureFixture[str],
) -> None:
    reference_workbook["Portfolio"]["H4"] = "987,65 zł"
    path = save_workbook(reference_workbook)

    assert main(["check-reference", str(path)]) == 1

    output = capsys.readouterr()
    assert output.out == ""
    assert "Portfolio!H4" in output.err
    assert "Google Sheets" in output.err
    assert "987" not in output.err
    assert server_runs == []
