from typing import Any
import re


class Tokenizer:
    """Now this is the first version of tokenization."""
    def __init__(
        self,
        chunks: list[tuple[int, int]],
        file_path: str
    ) -> None:
        self.chunks: list[tuple[int, int]] = chunks
        self.file_path: str = file_path
        self.raw_text: str = self.get_raw_text

    @property
    def get_raw_text(self) -> str:
        """Gets the raw text"""
        try:
            with open(self.file_path, 'r') as f:
                return f.read()
        except (FileNotFoundError, PermissionError, FileExistsError):
            return ""

    def extract_whole_token(
        self,
        chunk: tuple[int, int]
    ) -> list[str | None]:
        """extract tokens (alphanumeric) and `_`"""
        if not len(self.raw_text):
            return [None]
        # lowercase the text
        text = self.raw_text[chunk[0]:chunk[1]].lower()
        return re.findall(r"[a-zA-Z0-9_]+", text)

    def extract_split_tokens(
        self,
        chunk: tuple[int, int]
    ) -> list[str | None]:
        """extract tokens (alphanumeric)"""
        if not len(self.raw_text):
            return [None]
        text = self.raw_text[chunk[0]:chunk[1]].lower()

        return re.findall(r"[a-zA-Z0-9]+", text)
 
    def union_lists(
        self,
        res1: list[str | None],
        res2: list[str | None]
    ) -> list[str | None]:
        """Union the two extracts"""
        if res1[0] is None or res2[0] is None:
            return [None]
        return res1 + res2

    def attach_result(self) -> dict[str, list[dict[str, Any]]]:
        """Attach the result into a dict result"""
        fill_in_this_list_ll: list[dict[str, Any]] = []
 
        for c in self.chunks:
            fill_here: dict[str, Any] = {}
            tokens_res1 = self.extract_whole_token(c)
            tokens_res2 = self.extract_split_tokens(c)
            tokens = self.union_lists(tokens_res1, tokens_res2)
            start, end = c[0], c[-1]
            fill_here['chunk'] = f"{start}_{end}"
            fill_here['tokens'] = tokens
            fill_here['start'] = start
            fill_here['end'] = end
            fill_here['file_path'] = self.file_path
            fill_in_this_list_ll.append(fill_here)

        return {"chunks_tokens": fill_in_this_list_ll}


if __name__ == "__main__":
    import sys
    from src.index.chunker.python_chunker import PythonChunker
    from src.index.chunker.docs_chunker import MarkdownChunker
    import json


    def save(file_path, data):
        with open(file_path, 'w+') as f:
            json.dump(data, f, indent=2)

    file_path, mcs = sys.argv[1], int(sys.argv[2])
    docs_or_python = sys.argv[3]
    seps = ["\n\n", "\n", " "]

    if docs_or_python.lower() == "python":
        chunker = PythonChunker(file_path)
    elif docs_or_python.lower() == "markdown":
        chunker = MarkdownChunker(file_path)

    chunks = chunker.chunks(mcs, seps)
    tokenizer = Tokenizer(chunks, file_path)

    res = tokenizer.attach_result()
    file_to_dump = "res.json"
    print(f"res -> {file_to_dump}")
    save(file_to_dump, res)
