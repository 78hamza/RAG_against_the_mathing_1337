"""Chunkers: the subject says one chunk over 2000 chars invalidates the file."""
import pytest

from src.index.chunker.docs_chunker import MarkdownChunker
from src.index.chunker.python_chunker import PythonChunker

SEPS = ["\n\n", "\n", " "]


def assert_tiles(spans, text):
    """Spans must be non-empty, ordered, gap-free and cover the file."""
    assert spans, "no spans produced"
    assert spans[0][0] == 0
    assert spans[-1][1] == len(text)
    for (s, e) in spans:
        assert e > s, f"empty span {(s, e)}"
    for (_, e1), (s2, _) in zip(spans, spans[1:]):
        assert e1 == s2, f"gap or overlap between {e1} and {s2}"


# ---------- get_candidate ----------

def test_get_candidate_positions_after_separator(write):
    c = MarkdownChunker(write("a.md", "ab\n\ncd\n\nef"))
    text = c.raw_data
    assert c.get_candidate((0, len(text)), text, "\n\n") == [0, 4, 8, 10]


def test_get_candidate_no_separator(write):
    c = MarkdownChunker(write("a.md", "abcdef"))
    assert c.get_candidate((0, 6), "abcdef", "\n\n") == [0, 6]


# ---------- fixed size fallback ----------

@pytest.mark.parametrize("n,mcs", [(1, 1), (10, 3), (9, 3), (2000, 2000),
                                   (2001, 2000), (5000, 7)])
def test_fixed_size_tiles_and_caps(write, n, mcs):
    c = MarkdownChunker(write("a.md", "x" * n))
    spans = c.split_by_fixed_size((0, n), mcs)
    assert_tiles(spans, "x" * n)
    assert all(e - s <= mcs for s, e in spans)


def test_fixed_size_empty_span_returns_nothing(write):
    c = MarkdownChunker(write("a.md", "abc"))
    assert c.split_by_fixed_size((2, 2), 5) == []


# ---------- recursive splitter ----------

def test_recursive_small_text_single_chunk(write):
    text = "short text"
    c = MarkdownChunker(write("a.md", text))
    assert c.recursive_splits((0, len(text)), text, 100, SEPS) == [(0, 10)]


def test_recursive_respects_cap_and_tiles(write):
    text = ("word " * 40 + "\n\n") * 10
    c = MarkdownChunker(write("a.md", text))
    spans = c.recursive_splits((0, len(text)), text, 120, SEPS)
    assert_tiles(spans, text)
    assert all(e - s <= 120 for s, e in spans)


def test_recursive_prefers_paragraph_boundaries(write):
    text = "a" * 50 + "\n\n" + "b" * 50 + "\n\n" + "c" * 50
    c = MarkdownChunker(write("a.md", text))
    spans = c.recursive_splits((0, len(text)), text, 60, SEPS)
    assert_tiles(spans, text)
    for s, e in spans[:-1]:
        assert text[e - 2:e] == "\n\n"


def test_recursive_falls_through_to_fixed_size(write):
    text = "x" * 500  # no separator at all
    c = MarkdownChunker(write("a.md", text))
    spans = c.recursive_splits((0, 500), text, 100, SEPS)
    assert_tiles(spans, text)
    assert len(spans) == 5


def test_recursive_with_empty_separator_list(write):
    text = "a b c d e f g h"
    c = MarkdownChunker(write("a.md", text))
    spans = c.recursive_splits((0, len(text)), text, 4, [])
    assert_tiles(spans, text)
    assert all(e - s <= 4 for s, e in spans)


@pytest.mark.parametrize("mcs", [1, 2, 7, 50, 200, 2000])
def test_recursive_invariants_many_sizes(write, mcs):
    text = "Para one is here.\n\nSecond para\nwith a line break.\n\n" * 30
    c = MarkdownChunker(write("a.md", text))
    spans = c.recursive_splits((0, len(text)), text, mcs, SEPS)
    assert_tiles(spans, text)
    assert max(e - s for s, e in spans) <= mcs


# ---------- Markdown chunker ----------

def test_markdown_splits_on_headers(write, md_text):
    c = MarkdownChunker(write("a.md", md_text))
    spans = c.chunks(2000, SEPS)
    assert_tiles(spans, md_text)
    starts = [md_text[s:e].lstrip().startswith("#") for s, e in spans]
    assert starts[0] is True
    # the three real headers open three sections
    assert sum(md_text[s:e].startswith("#") for s, e in spans) == 3


def test_markdown_ignores_hash_inside_fence(write, md_text):
    c = MarkdownChunker(write("a.md", md_text))
    spans = c.chunks(2000, SEPS)
    for s, e in spans:
        assert not md_text[s:e].startswith("# not a header")


def test_markdown_keeps_final_section(write, md_text):
    c = MarkdownChunker(write("a.md", md_text))
    spans = c.chunks(2000, SEPS)
    assert md_text[spans[-1][0]:spans[-1][1]].endswith("trailing newline")


def test_markdown_without_headers_is_one_chunk(write):
    text = "just some text\nwithout headers\n"
    c = MarkdownChunker(write("a.md", text))
    assert c.chunks(2000, SEPS) == [(0, len(text))]


def test_markdown_giant_section_is_cut_to_cap(write):
    text = "# H\n\n" + ("sentence number one. " * 400)
    c = MarkdownChunker(write("a.md", text))
    spans = c.chunks(2000, SEPS)
    assert_tiles(spans, text)
    assert all(e - s <= 2000 for s, e in spans)
    assert len(spans) >= 4


def test_markdown_unicode_offsets_are_character_offsets(write):
    text = "# Titre\n\nélève naïf ☃ " * 5 + "\n"
    c = MarkdownChunker(write("a.md", text))
    spans = c.chunks(40, SEPS)
    assert_tiles(spans, text)
    assert "".join(text[s:e] for s, e in spans) == text


# ---------- Python chunker ----------

def test_python_chunks_tile_and_cap(write, py_text):
    c = PythonChunker(write("a.py", py_text))
    spans = c.chunks(2000, SEPS)
    assert_tiles(spans, py_text)


def test_python_splits_on_defs_and_classes(write, py_text):
    c = PythonChunker(write("a.py", py_text))
    spans = c.chunks(2000, SEPS)
    heads = [py_text[s:e].lstrip().split("\n")[0] for s, e in spans]
    assert any(h.startswith("class A") for h in heads)
    assert any(h.startswith("def top") for h in heads)
    assert any(h.startswith("def f") for h in heads)


def test_python_decorator_stays_with_its_function(write, py_text):
    c = PythonChunker(write("a.py", py_text))
    spans = c.chunks(2000, SEPS)
    chunk = next(py_text[s:e] for s, e in spans if "def g" in py_text[s:e])
    assert "@property" in chunk


def test_python_module_header_is_separate_from_first_class(write, py_text):
    c = PythonChunker(write("a.py", py_text))
    spans = c.chunks(2000, SEPS)
    first = py_text[spans[0][0]:spans[0][1]]
    assert "import os" in first
    assert "class A" not in first


def test_python_huge_function_is_cut_to_cap(write):
    body = "".join(f"    x{i} = {i}\n" for i in range(600))
    text = "def big():\n" + body
    c = PythonChunker(write("a.py", text))
    spans = c.chunks(2000, SEPS)
    assert_tiles(spans, text)
    assert all(e - s <= 2000 for s, e in spans)


def test_python_empty_file_does_not_crash(write):
    c = PythonChunker(write("a.py", ""))
    assert c.chunks(2000, SEPS) == []


def test_markdown_empty_file_does_not_crash(write):
    c = MarkdownChunker(write("a.md", ""))
    assert c.chunks(2000, SEPS) == []


def test_python_file_without_trailing_newline(write):
    text = "def f():\n    return 1"
    c = PythonChunker(write("a.py", text))
    spans = c.chunks(2000, SEPS)
    assert_tiles(spans, text)
