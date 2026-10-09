from unittest.mock import Mock

import pytest

# Adjust these imports to match your actual project.
from src.hybrid_retriever import HybridRetriever


@pytest.fixture
def hybrid_retriever() -> HybridRetriever:
    lexical = Mock()
    semantic = Mock()

    lexical.search.return_value = [
        {"file_path": "docs/lora.md", "start": 0, "end": 100},
        {"file_path": "docs/attention.md", "start": 0, "end": 80},
    ]
    semantic.search.return_value = [
        {"file_path": "docs/attention.md", "start": 0, "end": 80},
        {"file_path": "docs/lora.md", "start": 0, "end": 100},
    ]

    return HybridRetriever(
        lexical_retriever=lexical,
        semantic_retriever=semantic,
    )


def test_hybrid_search_returns_results(
    hybrid_retriever: HybridRetriever,
) -> None:
    results = hybrid_retriever.search("LoRA", k=2)

    assert results
    assert len(results) <= 2


def test_hybrid_search_respects_top_k(
    hybrid_retriever: HybridRetriever,
) -> None:
    results = hybrid_retriever.search("LoRA", k=1)

    assert len(results) <= 1


def test_hybrid_search_combines_both_rankings(
    hybrid_retriever: HybridRetriever,
) -> None:
    hybrid_retriever.search("LoRA", k=2)

    hybrid_retriever.lexical_retriever.search.assert_called_once()
    hybrid_retriever.semantic_retriever.search.assert_called_once()


def test_hybrid_search_does_not_duplicate_sources(
    hybrid_retriever: HybridRetriever,
) -> None:
    results = hybrid_retriever.search("LoRA", k=5)
    paths = [result["file_path"] for result in results]

    assert len(paths) == len(set(paths))


@pytest.mark.parametrize("k", [0, -1])
def test_hybrid_search_rejects_invalid_k(
    hybrid_retriever: HybridRetriever,
    k: int,
) -> None:
    with pytest.raises((ValueError, TypeError)):
        hybrid_retriever.search("LoRA", k=k)