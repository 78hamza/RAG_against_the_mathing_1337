import json
from pathlib import Path

import pytest

# Adjust these imports to match your actual project.
from src.indexer import Indexer


def test_index_creates_output(tmp_path: Path) -> None:
    source = tmp_path / "sample.md"
    source.write_text("# LoRA\nLoRA adapts model weights.", encoding="utf-8")

    output = tmp_path / "processed"
    indexer = Indexer(
        source_path=tmp_path,
        output_path=output,
        max_chunk_size=2000,
    )

    indexer.index()

    assert output.exists()
    assert any(output.iterdir())


def test_index_contains_source_metadata(tmp_path: Path) -> None:
    source = tmp_path / "sample.md"
    source.write_text("A small test document.", encoding="utf-8")

    output = tmp_path / "processed"
    indexer = Indexer(
        source_path=tmp_path,
        output_path=output,
        max_chunk_size=2000,
    )
    indexer.index()

    json_files = list(output.glob("*.json"))
    assert json_files

    data = json.loads(json_files[0].read_text(encoding="utf-8"))
    serialized = json.dumps(data)

    assert "sample.md" in serialized


def test_index_handles_empty_directory(tmp_path: Path) -> None:
    output = tmp_path / "processed"
    indexer = Indexer(
        source_path=tmp_path / "empty",
        output_path=output,
        max_chunk_size=2000,
    )

    (tmp_path / "empty").mkdir()

    indexer.index()

    assert output.exists()


def test_index_rejects_missing_source(tmp_path: Path) -> None:
    indexer = Indexer(
        source_path=tmp_path / "missing",
        output_path=tmp_path / "processed",
        max_chunk_size=2000,
    )

    with pytest.raises((FileNotFoundError, ValueError)):
        indexer.index()