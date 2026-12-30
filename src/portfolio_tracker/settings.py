"""Application settings: the only place that knows where private data lives."""

import os
from dataclasses import dataclass
from pathlib import Path

DATA_DIR_VARIABLE = "PORTFOLIO_DATA_DIR"

# uv installs the project in editable mode, so this file stays in <project>/src.
PROJECT_DIR = Path(__file__).resolve().parents[2]


@dataclass(frozen=True)
class Settings:
    data_dir: Path


def load_settings() -> Settings:
    """Read settings from the environment without creating anything on disk."""
    configured = os.environ.get(DATA_DIR_VARIABLE) or "data"
    # Joining keeps an absolute path as is and anchors a relative one in the project.
    return Settings(data_dir=PROJECT_DIR / Path(configured).expanduser())
