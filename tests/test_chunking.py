from pathlib import Path

import pytest

# Adjust these imports to match your actual project.
from src.index.chunker import docs_chunker, python_chunker

DOCS = docs_chunker.MarkdownChunker()

@pytest.mark.parametrize("content", ["", "   ", "\n\n"])
def test_markdown_empty_content(content: str) -> None:
    chunks = docs_chunker(content, max_chunk_size=2000)
    assert chunks == [] or all(not chunk.strip() for chunk in chunks)


def test_markdown_chunks_respect_max_size() -> None:
    content = "\n\n".join(f"Section {i}\n" + "x" * 150 for i in range(30))

    chunks = docs_chunker(content, max_chunk_size=200)

    assert chunks
    assert all(len(chunk) <= 200 for chunk in chunks)


def test_markdown_preserves_content() -> None:
    content = "# Title\n\nFirst paragraph.\n\nSecond paragraph."

    chunks = docs_chunker(content, max_chunk_size=2000)

    combined = "\n".join(chunks)
    assert "Title" in combined
    assert "First paragraph." in combined
    assert "Second paragraph." in combined


def test_python_chunks_are_valid_python() -> None:
    import ast

    content = """
def first():
    return 1

class Example:
    def second(self):
        return 2
"""
    chunks = python_chunker(content, max_chunk_size=2000)

    assert chunks
    for chunk in chunks:
        ast.parse(chunk)


def test_python_chunks_respect_max_size() -> None:
    content = "\n".join(
        f"def function_{i}():\n    return {i}\n"
        for i in range(100)
    )

    chunks = python_chunker(content, max_chunk_size=500)

    assert chunks
    assert all(len(chunk) <= 500 for chunk in chunks)


@pytest.mark.parametrize("size", [0, -1])
def test_chunking_rejects_invalid_max_size(size: int) -> None:
    with pytest.raises((ValueError, TypeError)):
        docs_chunker("Some content", max_chunk_size=size)
