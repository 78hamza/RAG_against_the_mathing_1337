import json
import subprocess
import sys
from pathlib import Path

import pytest


PROJECT_ROOT = Path(__file__).resolve().parents[1]


def run_cli(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-m", "src", *args],
        cwd=PROJECT_ROOT,
        capture_output=True,
        text=True,
        timeout=120,
        check=False,
    )


def test_cli_help() -> None:
    result = run_cli("--help")

    assert result.returncode == 0


def test_cli_handles_unknown_command() -> None:
    result = run_cli("not_a_real_command")

    assert result.returncode != 0


def test_cli_handles_empty_search_query() -> None:
    result = run_cli("search", "", "--k", "5")

    assert "Traceback" not in result.stderr


def test_cli_handles_invalid_k() -> None:
    result = run_cli("search", "LoRA", "--k", "0")

    assert "Traceback" not in result.stderr


def test_cli_handles_missing_dataset() -> None:
    result = run_cli(
        "search_dataset",
        "--dataset_path",
        "missing_test_dataset.json",
        "--k",
        "5",
    )

    assert "Traceback" not in result.stderr


def test_cli_handles_malformed_json(tmp_path: Path) -> None:
    dataset = tmp_path / "malformed.json"
    dataset.write_text("{not valid json", encoding="utf-8")

    result = run_cli(
        "search_dataset",
        "--dataset_path",
        str(dataset),
        "--k",
        "5",
    )

    assert "Traceback" not in result.stderr
