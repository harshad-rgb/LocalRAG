import importlib.util
import os
import sys
from pathlib import Path


ROOT_DIR = Path(__file__).resolve().parents[2]
BACKEND_DIR = ROOT_DIR / "backend"


def _load_module(module_name: str, file_path: Path):
    spec = importlib.util.spec_from_file_location(module_name, str(file_path))
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def test_backend_config_uses_safe_default_port(monkeypatch):
    monkeypatch.delenv("API_PORT", raising=False)

    config_module = _load_module(
        "test_backend_config_module",
        BACKEND_DIR / "app" / "config.py",
    )

    assert config_module.API_PORT == 8001


def test_run_defaults_disable_reload_on_windows(monkeypatch):
    monkeypatch.delenv("PRODUCTION", raising=False)
    monkeypatch.setattr("platform.system", lambda: "Windows")

    if str(BACKEND_DIR) not in sys.path:
        sys.path.insert(0, str(BACKEND_DIR))

    run_module = _load_module(
        "test_backend_run_module",
        BACKEND_DIR / "run.py",
    )

    assert run_module.should_enable_reload() is False
