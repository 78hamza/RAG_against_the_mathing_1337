"""BM25: k1=1.2, b=0.75, smoothed IDF, descending order."""
import math

import pytest

from src.retriever.bm25_index import Retriever

K1, B = 1.2, 0.75


def make(query, idx, k1=K1, b=B):
    return Retriever(query, idx["chunk_meta"], idx["chunk_stats"],
                     idx["postings"], idx["N"], idx["avgdl"], k1, b)


def expected(term, cid, idx, k1=K1, b=B):
    df = len(idx["postings"][term])
    tf = idx["postings"][term][cid]
    dl = idx["chunk_stats"][cid]
    idf = math.log(1 + (idx["N"] - df + 0.5) / (df + 0.5))
    return idf * tf * (k1 + 1) / (tf + k1 * (1 - b + b * dl / idx["avgdl"]))


def test_query_terms_are_tokenized(toy_index):
    assert make("LoRA Serving", toy_index).query_terms == ["lora", "serving"]


def test_top_result_is_most_relevant(toy_index):
    res = make("lora serving adapter", toy_index).bm25_search(3)
    assert next(iter(res[0])) == "a.md::0_10"


def test_scores_match_formula(toy_index):
    r = make("fp8", toy_index)
    out = r.bm25_search(1)
    cid, score = next(iter(out[0].items()))
    assert cid == "a.md::10_20"
    assert score == pytest.approx(round(expected("fp8", cid, toy_index), 3))


def test_scores_sum_over_terms(toy_index):
    out = make("lora adapter", toy_index).bm25_search(5)
    got = {next(iter(d)): next(iter(d.values())) for d in out}
    cid = "a.md::0_10"
    want = expected("lora", cid, toy_index) + expected("adapter", cid, toy_index)
    assert got[cid] == pytest.approx(round(want, 3))


def test_sorted_descending(toy_index):
    out = make("lora server", toy_index).bm25_search(10)
    scores = [next(iter(d.values())) for d in out]
    assert scores == sorted(scores, reverse=True)


def test_top_k_limits_results(toy_index):
    assert len(make("lora", toy_index).bm25_search(2)) == 2
    assert len(make("lora", toy_index).bm25_search(1)) == 1


def test_top_k_larger_than_matches(toy_index):
    assert len(make("fp8", toy_index).bm25_search(50)) == 1


def test_unknown_terms_are_skipped(toy_index):
    assert make("zzzunknown", toy_index).bm25_search(5) == []


def test_mixed_known_and_unknown_terms(toy_index):
    out = make("zzzunknown fp8", toy_index).bm25_search(5)
    assert [next(iter(d)) for d in out] == ["a.md::10_20"]


def test_empty_query_returns_empty(toy_index):
    assert make("", toy_index).bm25_search(5) == []


def test_each_result_is_single_key_dict(toy_index):
    for d in make("lora", toy_index).bm25_search(5):
        assert isinstance(d, dict) and len(d) == 1


def test_idf_never_negative_even_for_common_term(toy_index):
    """A term in every chunk must not produce a negative score."""
    for cid in toy_index["chunk_stats"]:
        toy_index["postings"].setdefault("common", {})[cid] = 1
    out = make("common", toy_index).bm25_search(5)
    assert all(next(iter(d.values())) >= 0 for d in out)


def test_shorter_chunk_wins_on_equal_tf():
    idx = {
        "chunk_meta": {"chunks": {
            "s": {"tokens": ["x", "a"]},
            "l": {"tokens": ["x"] + ["pad"] * 20},
        }},
        "chunk_stats": {"s": 2, "l": 21},
        "postings": {"x": {"s": 1, "l": 1}},
        "N": 2, "avgdl": 11.5,
    }
    out = make("x", idx).bm25_search(2)
    assert [next(iter(d)) for d in out] == ["s", "l"]


def test_higher_tf_wins_with_equal_length():
    idx = {
        "chunk_meta": {"chunks": {
            "hi": {"tokens": ["x", "x", "x"]},
            "lo": {"tokens": ["x", "y", "z"]},
        }},
        "chunk_stats": {"hi": 3, "lo": 3},
        "postings": {"x": {"hi": 3, "lo": 1}, "y": {"lo": 1}, "z": {"lo": 1}},
        "N": 2, "avgdl": 3.0,
    }
    out = make("x", idx).bm25_search(2)
    assert next(iter(out[0])) == "hi"
