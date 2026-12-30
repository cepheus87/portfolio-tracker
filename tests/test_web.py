from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from portfolio_tracker.settings import Settings
from portfolio_tracker.web import create_app


@pytest.fixture
def client(tmp_path: Path) -> TestClient:
    app = create_app(Settings(data_dir=tmp_path))
    return TestClient(app, base_url="http://127.0.0.1:8101")


def test_index_is_polish_and_shows_data_dir(client: TestClient, tmp_path: Path) -> None:
    response = client.get("/")

    assert response.status_code == 200
    assert response.headers["content-type"] == "text/html; charset=utf-8"
    assert '<html lang="pl">' in response.text
    assert "Aplikacja działa" in response.text
    assert str(tmp_path) in response.text


@pytest.mark.parametrize("host", ["127.0.0.1", "127.0.0.1:8101", "localhost:8101"])
def test_local_host_is_accepted(client: TestClient, host: str) -> None:
    assert client.get("/", headers={"Host": host}).status_code == 200


@pytest.mark.parametrize(
    "host", ["example.com", "example.com:8101", "127.0.0.1.example.com", "192.168.1.10"]
)
def test_foreign_host_is_rejected(
    client: TestClient, tmp_path: Path, host: str
) -> None:
    response = client.get("/", headers={"Host": host})

    assert response.status_code == 400
    assert str(tmp_path) not in response.text


def test_telemetry_export_stays_off(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("FASTAPI_OTEL_AUTO_CONFIGURE", "true")

    app = create_app(Settings(data_dir=tmp_path))

    # FastAPI has no public way to read this, so a change of the private name
    # fails the test instead of letting it pass without checking anything.
    assert app._telemetry["auto_configure"] is False


@pytest.mark.parametrize("path", ["/docs", "/redoc", "/openapi.json"])
def test_api_documentation_is_disabled(client: TestClient, path: str) -> None:
    assert client.get(path).status_code == 404
