"""Tests for the static project configuration."""

import tomllib
from pathlib import Path

from delivery_pulse import __version__
from delivery_pulse.config import CONFIG, ProjectConfig


def test_first_release_configuration() -> None:
    assert CONFIG.business_timezone == "Europe/Moscow"
    assert CONFIG.currency_code == "RUB"
    assert CONFIG.encoding.lower() == "utf-8"
    assert isinstance(CONFIG.default_seed, int)


def test_project_config_is_typed_and_has_stable_defaults() -> None:
    assert ProjectConfig() == CONFIG


def test_package_version_matches_project_metadata() -> None:
    project_file = Path(__file__).resolve().parents[1] / "pyproject.toml"
    project = tomllib.loads(project_file.read_text(encoding="utf-8"))
    assert __version__ == project["project"]["version"]
