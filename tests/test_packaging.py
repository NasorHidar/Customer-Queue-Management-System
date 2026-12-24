from pathlib import Path

import tomllib


def test_pyproject_contains_required_build_and_test_configuration():
    project = Path(__file__).resolve().parents[1]
    config = tomllib.loads((project / "pyproject.toml").read_text(encoding="utf-8"))

    assert config["project"]["requires-python"] == ">=3.10"
    dev_dependencies = config["project"]["optional-dependencies"]["dev"]
    assert any(dependency.startswith("pytest") for dependency in dev_dependencies)
    assert any(dependency.startswith("build") for dependency in dev_dependencies)
    assert config["tool"]["pytest"]["ini_options"]["testpaths"] == ["tests"]
    assert config["tool"]["setuptools"]["py-modules"] == ["queue_gui"]
    assert config["tool"]["setuptools"]["packages"] == ["src"]
    assert "queue-simulator" in config["project"]["scripts"]


def test_anime_theme_palette_is_configured():
    from src.gui import DARK, LIGHT

    assert DARK["acc"] == "#6c63ff"
    assert DARK["acc2"] == "#25d9ff"
    assert DARK["pink"] == "#ff66c4"
    assert LIGHT["bg"] == "#edf1ff"
