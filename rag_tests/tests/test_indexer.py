"""Indexer end to end on a tiny corpus."""
import json
import os

import pytest

from src.index.indexer import Indexer

SEPS = ["\n\n", "\n", " "]


@pytest.fixture
def built(workspace):
    corpus = "data/raw/vllm-0.10.1"
    idx = Indexer(corpus)
    idx.chunk_meta_generate(SEPS, 2000)
    idx.postings_and_chunk_stats()
    idx.res_file("data/processed", "data/processed/chunk_meta.json",
                 "data/processed/chunk_stats.json",
                 "data/processed/postings_list.json",
                 "data/processed/other_meta_data.json")
    return workspace


def load(name):
    with open(f"data/processed/{name}.json") as f:
        return json.load(f)


def test_four_index_files_are_written(built):
    for n in ("chunk_meta", "chunk_stats", "postings_list", "other_meta_data"):
        assert os.path.isfile(f"data/processed/{n}.json")


def test_only_md_and_py_files_are_indexed(workspace):
    (workspace / "data/raw/vllm-0.10.1/notes.txt").write_text("skip me")
    (workspace / "data/raw/vllm-0.10.1/img.png").write_text("skip")
    idx = Indexer("data/raw/vllm-0.10.1")
    idx.chunk_meta_generate(SEPS, 2000)
    exts = {os.path.splitext(m["file_path"])[1]
            for m in idx.chunk_meta["chunks"].values()}
    assert exts <= {".md", ".py"}
    assert exts == {".md", ".py"}


def test_every_chunk_within_cap(built):
    for m in load("chunk_meta")["chunks"].values():
        assert 0 < m["end"] - m["start"] <= 2000


@pytest.mark.parametrize("mcs", [1, 5, 50, 500])
def test_cap_holds_for_small_sizes(workspace, mcs):
    idx = Indexer("data/raw/vllm-0.10.1")
    idx.chunk_meta_generate(SEPS, mcs)
    for m in idx.chunk_meta["chunks"].values():
        assert 0 < m["end"] - m["start"] <= mcs


def test_chunk_ids_encode_path_and_offsets(built):
    for cid, m in load("chunk_meta")["chunks"].items():
        assert cid == f"{m['file_path']}::{m['start']}_{m['end']}"


def test_chunks_tile_every_file(built):
    by_file: dict[str, list[tuple[int, int]]] = {}
    for m in load("chunk_meta")["chunks"].values():
        by_file.setdefault(m["file_path"], []).append((m["start"], m["end"]))
    assert by_file
    for path, spans in by_file.items():
        spans.sort()
        text = open(path).read()
        assert spans[0][0] == 0 and spans[-1][1] == len(text)
        for (_, e), (s, _) in zip(spans, spans[1:]):
            assert e == s


def test_file_paths_exist_as_stored(built):
    """The subject needs file_path to match exactly, so it must be openable."""
    for m in load("chunk_meta")["chunks"].values():
        assert os.path.isfile(m["file_path"])


def test_stats_match_token_counts(built):
    meta, stats = load("chunk_meta")["chunks"], load("chunk_stats")
    assert set(stats) == set(meta)
    for cid, m in meta.items():
        assert stats[cid] == len(m["tokens"])


def test_n_and_avgdl(built):
    other, stats = load("other_meta_data"), load("chunk_stats")
    assert other["N"] == len(stats)
    assert other["avgdl"] == pytest.approx(sum(stats.values()) / len(stats))


def test_postings_term_frequencies(built):
    meta, postings = load("chunk_meta")["chunks"], load("postings_list")
    for term, plist in postings.items():
        for cid, tf in plist.items():
            assert tf == meta[cid]["tokens"].count(term) >= 1


def test_postings_cover_every_token(built):
    meta, postings = load("chunk_meta")["chunks"], load("postings_list")
    for cid, m in meta.items():
        for t in set(m["tokens"]):
            assert cid in postings[t]


def test_known_term_is_findable(built):
    assert "lora" in load("postings_list")
    assert "load_lora_adapter" in load("postings_list")
