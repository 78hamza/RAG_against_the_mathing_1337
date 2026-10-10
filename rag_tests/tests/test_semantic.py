import numpy as np
import pytest

from src.semantic_retriever.semantic_search import SemanticSearch


class FakeModel:
    def __init__(self, vec):
        self.vec = np.array(vec, dtype=float)

    def encode(self, *_a, **_k):
        return self.vec


def searcher(vec, index):
    return SemanticSearch(FakeModel(vec), index)


def test_cosine_identical_is_one():
    assert SemanticSearch.cosine_sim_score([1, 2, 3], [1, 2, 3]) == pytest.approx(1)


def test_cosine_orthogonal_is_zero():
    assert SemanticSearch.cosine_sim_score([1, 0], [0, 1]) == pytest.approx(0)


def test_cosine_opposite_is_minus_one():
    assert SemanticSearch.cosine_sim_score([1, 1], [-1, -1]) == pytest.approx(-1)


def test_cosine_ignores_magnitude():
    a = SemanticSearch.cosine_sim_score([1, 2], [2, 4])
    assert a == pytest.approx(1)


def test_cosine_zero_vector_does_not_crash():
    assert SemanticSearch.cosine_sim_score([0, 0], [1, 1]) == 0


def test_search_ranks_by_similarity():
    index = {"near": [1.0, 0.1], "far": [0.0, 1.0], "mid": [1.0, 1.0]}
    out = searcher([1.0, 0.0], index).semantic_search("q", 3)
    assert [next(iter(d)) for d in out] == ["near", "mid", "far"]


def test_search_top_k():
    index = {f"c{i}": [1.0, float(i)] for i in range(10)}
    assert len(searcher([1.0, 0.0], index).semantic_search("q", 4)) == 4


def test_search_scores_descending():
    index = {"a": [1, 0], "b": [1, 1], "c": [0, 1]}
    out = searcher([1, 0], index).semantic_search("q", 3)
    scores = [next(iter(d.values())) for d in out]
    assert scores == sorted(scores, reverse=True)


def test_search_empty_index():
    assert searcher([1, 0], {}).semantic_search("q", 5) == []
