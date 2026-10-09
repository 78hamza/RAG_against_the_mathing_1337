from pathlib import Path

import pytest

# Adjust these imports to match your actual project.
from src.retriever import Retriever


@pytest.fixture
def retriever() -> Retriever:
    chunks = {
        "docs/lora.md::0_45": {
            "file_path": "docs/lora.md",
            "start": 0,
            "end": 45,
            "text": "LoRA adapts a model using low-rank matrices.",
        },
        "docs/attention.md::0_40": {
            "file_path": "docs/attention.md",
            "start": 0,
            "end": 40,
            "text": "Attention computes relationships between tokens.",
        },
        "vllm/engine.py::0_35": {
            "file_path": "vllm/engine.py",
            "start": 0,
            "end": 35,
            "text": "The engine schedules model requests.",
        },
    }
    return Retriever(chunks=chunks)


def test_search_returns_results(retriever: Retriever) -> None:
    results = retriever.search("LoRA low-rank matrices", k=2)

    assert results
    assert len(results) <= 2


def test_search_respects_top_k(retriever: Retriever) -> None:
    results = retriever.search("model", k=1)

    assert len(results) <= 1


def test_search_returns_source_paths(retriever: Retriever) -> None:
    results = retriever.search("LoRA", k=3)

    assert results
    for result in results:
        assert result["file_path"]
        assert isinstance(result["file_path"], str)


def test_search_returns_valid_spans(retriever: Retriever) -> None:
    results = retriever.search("LoRA", k=3)

    for result in results:
        start = result["start"]
        end = result["end"]

        assert isinstance(start, int)
        assert isinstance(end, int)
        assert start >= 0
        assert end >= start
        assert end - start <= 2000


@pytest.mark.parametrize("query", ["", "   "])
def test_search_handles_empty_query(
    retriever: Retriever,
    query: str,
) -> None:
    results = retriever.search(query, k=5)
    assert results == []


@pytest.mark.parametrize("k", [0, -1])
def test_search_rejects_invalid_k(
    retriever: Retriever,
    k: int,
) -> None:
    with pytest.raises((ValueError, TypeError)):
        retriever.search("LoRA", k=k)


def test_search_handles_unrelated_query(retriever: Retriever) -> None:
    results = retriever.search(
        "unrelated topic with unknown terminology",
        k=5,
    )

    assert isinstance(results, list)