"""Load the scripts of scripts/ as modules, pointed at a temporary inventory."""

import importlib.util
from pathlib import Path

import pytest

SCRIPTS = Path(__file__).resolve().parent.parent / "scripts"


def load(name: str):
    spec = importlib.util.spec_from_file_location(name, SCRIPTS / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def write(root: Path, files: dict[str, str]) -> None:
    for rel, content in files.items():
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")


@pytest.fixture
def gen(tmp_path, monkeypatch):
    """gen_examples, reading tmp/inventory and writing tmp/inventory.example."""
    module = load("gen_examples")
    monkeypatch.setattr(module, "ROOT", tmp_path)
    monkeypatch.setattr(module, "SOURCE", tmp_path / "inventory")
    monkeypatch.setattr(module, "TARGET", tmp_path / "inventory.example")
    return module


@pytest.fixture
def hook(tmp_path, monkeypatch):
    """check_local_values, reading tmp/inventory."""
    module = load("check_local_values")
    monkeypatch.setattr(module, "ROOT", tmp_path)
    monkeypatch.setattr(module, "INVENTORY", tmp_path / "inventory")
    return module
