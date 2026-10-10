"""Reciprocal Rank Fusion: score = sum of 1 / (60 + rank)."""
import pytest

from src.hybrid_retriever.h_retriever import (
    hybrid_retriever, ranked_list_mapper, rrf,
)


def ranked(*ids):
    return [{i: 1.0} for i in ids]


def test_rrf_formula():
    assert rrf(1) == pytest.approx(1 / 61)
    assert rrf(10) == pytest.approx(1 / 70)
    assert rrf(1, k=10) == pytest.approx(1 / 11)


def test_rrf_decreases_with_rank():
    assert rrf(1) > rrf(2) > rrf(100)


def test_ranked_list_mapper_is_one_based():
    assert ranked_list_mapper(ranked("a", "b", "c")) == {"a": 1, "b": 2, "c": 3}


def test_ranked_list_mapper_empty():
    assert ranked_list_mapper([]) == {}


def test_chunk_in_both_lists_beats_chunk_in_one():
    out = hybrid_retriever(ranked("a", "b"), ranked("c", "a"), 3)
    assert next(iter(out[0])) == "a"


def test_union_includes_chunks_from_either_list():
    out = hybrid_retriever(ranked("a"), ranked("b"), 5)
    assert {next(iter(d)) for d in out} == {"a", "b"}


def test_missing_list_gets_no_fake_rank():
    out = hybrid_retriever(ranked("a"), [], 5)
    assert out == [{"a": round(1 / 61, 3)}]


def test_both_empty():
    assert hybrid_retriever([], [], 5) == []


def test_scores_are_summed_and_rounded():
    out = hybrid_retriever(ranked("a", "b"), ranked("b", "a"), 2)
    want = round(1 / 61 + 1 / 62, 3)
    assert [next(iter(d.values())) for d in out] == [want, want]


def test_sorted_descending():
    out = hybrid_retriever(ranked("a", "b", "c"), ranked("c", "d"), 10)
    scores = [next(iter(d.values())) for d in out]
    assert scores == sorted(scores, reverse=True)


def test_top_k_cut():
    out = hybrid_retriever(ranked("a", "b", "c"), ranked("d", "e", "f"), 4)
    assert len(out) == 4


def test_no_duplicate_chunks():
    out = hybrid_retriever(ranked("a", "b"), ranked("a", "b"), 10)
    ids = [next(iter(d)) for d in out]
    assert len(ids) == len(set(ids)) == 2
