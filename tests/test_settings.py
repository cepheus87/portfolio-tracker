from dataclasses import FrozenInstanceError
from pathlib import Path

import pytest

from portfolio_tracker import settings
from portfolio_tracker.settings import DATA_DIR_VARIABLE, Settings, load_settings


@pytest.fixture
def project_dir(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Fake project directory, with the command run from somewhere else."""
    project = tmp_path / "project"
    elsewhere = tmp_path / "elsewhere"
    project.mkdir()
    elsewhere.mkdir()
    monkeypatch.setattr(settings, "PROJECT_DIR", project)
    monkeypatch.chdir(elsewhere)
    return project


def test_project_dir_is_the_repository_root() -> None:
    assert (settings.PROJECT_DIR / "pyproject.toml").is_file()


def test_missing_variable_means_data_in_project(
    project_dir: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.delenv(DATA_DIR_VARIABLE, raising=False)

    assert load_settings().data_dir == project_dir / "data"


def test_empty_variable_means_data_in_project(
    project_dir: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv(DATA_DIR_VARIABLE, "")

    assert load_settings().data_dir == project_dir / "data"


def test_relative_path_starts_in_project(
    project_dir: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv(DATA_DIR_VARIABLE, "private/portfolio")

    assert load_settings().data_dir == project_dir / "private" / "portfolio"


def test_absolute_path_is_kept(
    project_dir: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv(DATA_DIR_VARIABLE, str(tmp_path / "absolute"))

    assert load_settings().data_dir == tmp_path / "absolute"


def test_home_is_expanded(
    project_dir: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("HOME", str(tmp_path / "home"))
    monkeypatch.setenv(DATA_DIR_VARIABLE, "~/portfolio")

    assert load_settings().data_dir == tmp_path / "home" / "portfolio"


def test_loading_creates_nothing(
    project_dir: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.delenv(DATA_DIR_VARIABLE, raising=False)

    load_settings()

    assert list(project_dir.iterdir()) == []


def test_settings_are_immutable(tmp_path: Path) -> None:
    loaded = Settings(data_dir=tmp_path)

    with pytest.raises(FrozenInstanceError):
        loaded.data_dir = tmp_path / "other"  # type: ignore[misc]
