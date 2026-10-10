"""CLI behaviour (src/__main__.py): validation, outputs, error paths.

No model is ever loaded: the LLM, tokenizer and embedding model are replaced
with fakes, and every file lives under pytest's tmp_path.
"""
import json
import os

import numpy as np
import pytest

import src.__main__ as cli
from src.schemas.student_search_result import StudentSearchResults

CAP = 2000


@pytest.fixture
def main():
    return cli.Main()


@pytest.fixture
def indexed(workspace, main):
    main.index(CAP)
    return main


@pytest.fixture
def dataset_file(workspace):
    path = workspace / "ds/questions.json"
    path.parent.mkdir()
    path.write_text(json.dumps({"rag_questions": [
        {"question_id": "q1", "question": "how to enable lora adapters"},
        {"question_id": "q2", "question": "fp8 weights memory"},
    ]}))
    return str(path)


# ---------- construction ----------

def test_constructor_loads_nothing():
    m = cli.Main()
    assert m._llm is None and m._tokenizer is None and m._embedding_model is None
    assert m.chunk_meta == {}


def test_factory_paths_are_relative():
    for f in cli.FactoryFiles:
        if isinstance(f.value, str) and "/" in f.value:
            assert not os.path.isabs(f.value), f.name


def test_bm25_constants():
    assert cli.FactoryFiles.K1.value == 1.2
    assert cli.FactoryFiles.B.value == 0.75


# ---------- index ----------

@pytest.mark.parametrize("bad", [0, -1, -2000])
def test_index_rejects_non_positive_size(workspace, main, bad):
    with pytest.raises(ValueError):
        main.index(bad)


def test_index_without_corpus_fails(tmp_path, monkeypatch, main):
    monkeypatch.chdir(tmp_path)
    with pytest.raises((FileNotFoundError, FileExistsError)):
        main.index(CAP)


def test_index_creates_files_and_message(workspace, main):
    msg = main.index(CAP)
    assert "Indexing Done" in msg
    for p in (cli.FactoryFiles.CHUNK_META_PATH, cli.FactoryFiles.CHUNK_STATS_PATH,
              cli.FactoryFiles.POSTINGS_PATH, cli.FactoryFiles.OTHER_META_DATA_PATH):
        assert os.path.isfile(p.value)


def test_index_is_repeatable(workspace, main):
    main.index(CAP)
    first = open(cli.FactoryFiles.CHUNK_META_PATH.value).read()
    cli.Main().index(CAP)
    assert open(cli.FactoryFiles.CHUNK_META_PATH.value).read() == first


def test_index_smaller_size_gives_more_chunks(workspace, main):
    main.index(CAP)
    big = len(json.load(open(cli.FactoryFiles.CHUNK_META_PATH.value))["chunks"])
    cli.Main().index(40)
    small = len(json.load(open(cli.FactoryFiles.CHUNK_META_PATH.value))["chunks"])
    assert small > big


# ---------- search ----------

@pytest.mark.parametrize("q", ["", None])
def test_search_rejects_empty_query(indexed, q):
    with pytest.raises(ValueError):
        indexed.search(q, 3)


@pytest.mark.parametrize("k", [0, -1, -10])
def test_search_rejects_bad_k(indexed, k):
    with pytest.raises(ValueError):
        indexed.search("lora", k)


def test_search_rejects_non_int_k(indexed):
    with pytest.raises((ValueError, TypeError)):
        indexed.search("lora", "3")


def test_search_without_index_fails(workspace, main):
    with pytest.raises((FileNotFoundError, FileExistsError)):
        main.search("lora", 3)


def test_search_returns_at_most_k(indexed):
    assert 0 < len(indexed.search("lora adapters", 2)) <= 2


def test_search_finds_the_right_file(indexed):
    top = indexed.search("fp8 weights reduce memory", 1)
    assert "quant.md" in next(iter(top[0]))


def test_search_finds_code_identifier(indexed):
    top = indexed.search("create_dummy_lora_weights", 1)
    assert "lora.py" in next(iter(top[0]))


def test_search_results_are_scored_dicts_sorted(indexed):
    out = indexed.search("lora", 5)
    scores = [next(iter(d.values())) for d in out]
    assert scores == sorted(scores, reverse=True)


def test_search_unknown_words_gives_empty_list(indexed):
    assert indexed.search("zzzzqqqq", 3) == []


def test_search_semantic_requires_embedded_index(indexed):
    with pytest.raises(FileNotFoundError):
        indexed.search("lora", 3, semantic=True)


def test_search_hybrid_requires_embedded_index(indexed):
    with pytest.raises(FileNotFoundError):
        indexed.search("lora", 3, hybrid=True)


def test_search_hybrid_fuses_both_lists(indexed, monkeypatch):
    with open(cli.FactoryFiles.EMBEDDED_INDEX_PATH.value, "w") as f:
        json.dump({}, f)
    sparse = indexed.search("lora", 5)
    dense_id = "data/raw/vllm-0.10.1/docs/quant.md::0_10"

    class FakeSearcher:
        def __init__(self, *_a, **_k):
            pass

    monkeypatch.setattr(cli, "SemanticSearch", FakeSearcher)
    monkeypatch.setattr(cli, "semantic_search",
                        lambda s, q, k: [{dense_id: 0.9}])
    indexed._embedding_model = object()
    indexed.embedded_index = {"x": np.zeros(2)}
    out = indexed.search("lora", 5, hybrid=True)
    ids = {next(iter(d)) for d in out}
    assert dense_id in ids
    assert ids >= {next(iter(d)) for d in sparse[:1]}


# ---------- search_dataset ----------

def test_search_dataset_writes_valid_file(indexed, dataset_file, workspace):
    out_dir = str(workspace / "out")
    msg = indexed.search_dataset(dataset_file, 3, out_dir)
    path = os.path.join(out_dir, "student_search_result.json")
    assert path in msg and os.path.isfile(path)
    data = StudentSearchResults(**json.load(open(path)))
    assert data.k == 3
    assert [r.question_id for r in data.search_results] == ["q1", "q2"]


def test_search_dataset_sources_are_valid(indexed, dataset_file, workspace):
    out_dir = str(workspace / "out")
    indexed.search_dataset(dataset_file, 5, out_dir)
    data = json.load(open(os.path.join(out_dir, "student_search_result.json")))
    for r in data["search_results"]:
        assert 0 < len(r["retrieved_sources"]) <= 5
        for s in r["retrieved_sources"]:
            size = s["last_character_index"] - s["first_character_index"]
            assert 0 < size <= CAP
            assert os.path.isfile(s["file_path"])
            text = cli.load_text(s["file_path"], s["first_character_index"],
                                 s["last_character_index"])
            assert len(text) == size


def test_search_dataset_returns_k_sources_not_one(indexed, dataset_file, workspace):
    """Regression: recall was flat because only one source was written."""
    out_dir = str(workspace / "out")
    indexed.search_dataset(dataset_file, 4, out_dir)
    data = json.load(open(os.path.join(out_dir, "student_search_result.json")))
    assert max(len(r["retrieved_sources"]) for r in data["search_results"]) > 1


def test_search_dataset_creates_missing_save_dir(indexed, dataset_file, workspace):
    out_dir = workspace / "a/b/c"
    indexed.search_dataset(dataset_file, 2, str(out_dir))
    assert (out_dir / "student_search_result.json").exists()


def test_search_dataset_missing_dataset(indexed, workspace):
    with pytest.raises(FileNotFoundError):
        indexed.search_dataset("nope.json", 3, str(workspace / "o"))


def test_search_dataset_empty_save_dir(indexed, dataset_file):
    with pytest.raises(ValueError):
        indexed.search_dataset(dataset_file, 3, "")


def test_search_dataset_without_index(workspace, main, dataset_file):
    with pytest.raises(NotImplementedError):
        main.search_dataset(dataset_file, 3, str(workspace / "o"))


def test_search_dataset_invalid_json(indexed, workspace):
    bad = workspace / "bad.json"
    bad.write_text("{not json")
    with pytest.raises(json.JSONDecodeError):
        indexed.search_dataset(str(bad), 3, str(workspace / "o"))


def test_search_dataset_empty_question_list(indexed, workspace):
    f = workspace / "empty.json"
    f.write_text(json.dumps({"rag_questions": []}))
    indexed.search_dataset(str(f), 3, str(workspace / "o"))
    data = json.load(open(workspace / "o/student_search_result.json"))
    assert data["search_results"] == [] and data["k"] == 3


# ---------- helpers ----------

def test_load_text_slices_by_characters(tmp_path):
    p = tmp_path / "t.txt"
    p.write_text("0123456789")
    assert cli.load_text(str(p), 2, 5) == "234"
    assert cli.load_text(str(p), 0, 100) == "0123456789"


def test_load_chunks_text_follows_chunk_meta(tmp_path):
    p = tmp_path / "t.txt"
    p.write_text("abcdefghij")
    meta = {"chunks": {"c1": {"file_path": str(p), "start": 0, "end": 3},
                       "c2": {"file_path": str(p), "start": 3, "end": 6}}}
    assert cli.load_chunks_text([{"c2": 1.0}, {"c1": 0.5}], meta) == ["def", "abc"]


def test_student_load_chunks(tmp_path):
    from src.schemas.minimal_source import MinimalSource
    p = tmp_path / "t.txt"
    p.write_text("abcdefghij")
    srcs = [MinimalSource(file_path=str(p), first_character_index=1,
                          last_character_index=4)]
    assert cli.student_load_chunks(srcs) == ["bcd"]


def test_load_docs_reads_four_files(tmp_path):
    paths = []
    for i, content in enumerate([{"a": 1}, {"b": 2}, {"c": 3}, {"N": 4}]):
        p = tmp_path / f"{i}.json"
        p.write_text(json.dumps(content))
        paths.append(str(p))
    assert cli.load_docs(*paths) == ({"a": 1}, {"b": 2}, {"c": 3}, {"N": 4})


# ---------- answer / answer_dataset (LLM faked) ----------

class FakeLLM:
    class config:
        max_position_embeddings = 4096


@pytest.fixture
def fake_llm(monkeypatch, main):
    calls = {}

    def fake_augument(query, chunks, tokenizer, max_len):
        calls["query"], calls["chunks"] = query, chunks
        return [{"role": "user", "content": query}]

    monkeypatch.setattr(cli, "augument", fake_augument)
    monkeypatch.setattr(cli, "generate", lambda *a, **k: "FAKE ANSWER")
    monkeypatch.setattr(cli, "students_question_answer",
                        lambda *a, **k: "FAKE ANSWER")
    main._llm, main._tokenizer = FakeLLM(), object()
    return calls


def test_answer_requires_index(workspace, main, fake_llm):
    with pytest.raises((ValueError, FileNotFoundError)):
        main.answer("lora", 3)


def test_answer_uses_retrieved_context(indexed, fake_llm):
    out = indexed.answer("fp8 weights", 2)
    assert out == "FAKE ANSWER"
    assert fake_llm["query"] == "fp8 weights"
    assert any("FP8" in c for c in fake_llm["chunks"])


def test_answer_propagates_bad_k(indexed, fake_llm):
    with pytest.raises(ValueError):
        indexed.answer("lora", 0)


def test_answer_dataset_missing_input(indexed, fake_llm, workspace):
    with pytest.raises(FileNotFoundError):
        indexed.answer_dataset("nope.json", str(workspace / "o"))


def test_answer_dataset_empty_save_dir(indexed, fake_llm, dataset_file, workspace):
    indexed.search_dataset(dataset_file, 2, str(workspace / "s"))
    with pytest.raises(ValueError):
        indexed.answer_dataset(str(workspace / "s/student_search_result.json"), "")


def test_answer_dataset_writes_answers(indexed, fake_llm, dataset_file, workspace):
    indexed.search_dataset(dataset_file, 2, str(workspace / "s"))
    msg = indexed.answer_dataset(
        str(workspace / "s/student_search_result.json"), str(workspace / "a"))
    path = workspace / "a/student_search_answer_result.json"
    assert str(path) in msg
    data = json.load(open(path))
    assert data["k"] == 2
    assert all(r["answer"] == "FAKE ANSWER" for r in data["search_results"])
    assert all(r["retrieved_sources"] for r in data["search_results"])


# ---------- evaluate ----------

def _eval_files(workspace, hit: bool):
    src_path = str(workspace / "data/raw/vllm-0.10.1/docs/quant.md")
    gt = {"rag_questions": [{
        "question_id": "q1", "question": "q", "answer": "a",
        "sources": [{"file_path": src_path, "first_character_index": 0,
                     "last_character_index": 40}]}]}
    got_path = src_path if hit else str(workspace / "other.md")
    st = {"k": 5, "search_results": [{
        "question_id": "q1", "question": "q",
        "retrieved_sources": [{"file_path": got_path,
                               "first_character_index": 0,
                               "last_character_index": 40}]}]}
    g, s = workspace / "gt.json", workspace / "st.json"
    g.write_text(json.dumps(gt))
    s.write_text(json.dumps(st))
    return str(s), str(g)


def test_evaluate_prints_recall_lines(workspace, main, capsys, monkeypatch):
    monkeypatch.setattr(cli, "rag_metrics_recall",
                        lambda ds, st, k, *a: 100.0)
    s, g = _eval_files(workspace, True)
    main.evaluate(s, g)
    out = capsys.readouterr().out
    for k in (1, 3, 5, 10):
        assert f"Recall@{k}:" in out


def test_evaluate_missing_files(workspace, main):
    s, g = _eval_files(workspace, True)
    with pytest.raises(FileNotFoundError):
        main.evaluate("missing.json", g)
    with pytest.raises(FileNotFoundError):
        main.evaluate(s, "missing.json")


# ---------- main() error handling ----------

def test_main_handles_bad_argument_without_crashing(workspace, monkeypatch, capsys):
    """A known user error must be reported, not crash with a stack trace."""
    monkeypatch.setattr("sys.argv", ["prog", "index", "--max_chunk_size=0"])
    try:
        cli.main()
    except SystemExit:
        pass  # Fire may exit with a status; a raw ValueError must not escape
    captured = capsys.readouterr()
    assert "max_chunk_size" in captured.out + captured.err
