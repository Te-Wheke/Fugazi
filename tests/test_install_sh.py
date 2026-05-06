from __future__ import annotations

import subprocess
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def _run_install(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["sh", str(ROOT / "install.sh"), *args],
        check=True,
        capture_output=True,
        text=True,
    )


def test_install_sh_help_lists_runtime_modes() -> None:
    completed = _run_install("--help")
    assert "--dev" in completed.stdout
    assert "--test" in completed.stdout
    assert "--dry-run" in completed.stdout


def test_install_sh_dry_run_uses_tui_and_bluetooth_extras() -> None:
    completed = _run_install("--dry-run")
    assert "install:" in completed.stdout
    assert ".[tui," in completed.stdout
    assert "pip install -e" in completed.stdout


def test_install_sh_dry_run_dev_mode_includes_tests() -> None:
    completed = _run_install("--dry-run", "--test")
    assert ".[dev,tui," in completed.stdout
    assert "test:" in completed.stdout
