from dataclasses import dataclass
from pathlib import Path

import pytest
import uvicorn
from fastapi import FastAPI

from portfolio_tracker.cli import main
from portfolio_tracker.settings import DATA_DIR_VARIABLE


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
