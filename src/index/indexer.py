"""
The indexer where we actually get the corpus and build three general
resources:
    chunk_meta: the chunks metadata:
        file_path, start, end and tokens
    chunk_stats: the length of each chunk (tokens)
    postings: the inverted index, which is mapping term with its
    accurancy in the documents (chunks).
    N: the number of documents (chunks)
    avgdl: the average size of the documents (chunks).
"""


import sys
import os
import json
from typing import Any
from collections import defaultdict
from tqdm import tqdm


from src.index.chunker.docs_chunker import MarkdownChunker
from src.index.chunker.python_chunker import PythonChunker
from src.index.tokenizer.tokenizer import tokenizer


class Indexer:
    def __init__(self, corpus_path: str) -> None:
        self.corpus_path = corpus_path
        self.chunk_meta: dict[str, dict[str, Any]] = {}
        self.postings: dict[str, dict[str, int]] = defaultdict(
            lambda: defaultdict(int)
        )
        self.chunk_stats: dict[str, int] = defaultdict(int)
        self.N: int = 0
        self.avgdl: float = 0
        self.markdown_files, self.python_files = (
            self.load_files
        )

    @property
    def load_files(self) -> tuple[list[str], list[str]]:
        """
        Loads all the markdown files from the data collection.

        Here i will choose files in the root directory, and
        the files under the docs directory.

        Returns:
            A list of absolute file paths.
        """
        res: list[str] = []
        python_res: list[str] = []

        root_files = os.listdir(self.corpus_path)
        docs_path = os.path.join(self.corpus_path, 'docs')
        vllm_path = os.path.join(self.corpus_path, 'vllm')
        docs_files = os.walk(docs_path)
        vllm_files = os.walk(vllm_path)

        for file in root_files:
            _, extension = os.path.splitext(file)
            if extension.lower() == ".md":
                res.append(os.path.join(self.corpus_path, file))

        for i in docs_files:
            for file in i[-1]:
                _, extension = os.path.splitext(file)
                if extension.lower() == ".md":
                    res.append(os.path.join(i[0], file))

        for i in vllm_files:
            for file in i[-1]:
                _, extension = os.path.splitext(file)
                if extension.lower() == ".py":
                    python_res.append(os.path.join(i[0], file))
        return (res, python_res)

    def markdown_chunks(
        self,
        file_path: str,
        mcs: int,
        seps: list[str]
    ) -> tuple[list[tuple[int, int]], str]:
        """
        Chunks markdown files, MarkdownChunker moduel

        Args:
            file_path: the source file.
            mcs: max chunk size.
            seps: the list of separators.

        Returns:
            A list of tuple chunks.
        """
        chunker = MarkdownChunker(file_path)
        return (chunker.chunks(mcs, seps), chunker.raw_data)

    def python_chunks(
        self,
        file_path: str,
        mcs: int,
        seps: list[str]
    ) -> tuple[list[tuple[int, int]], str]:
        """
        Chunks python files, PythonChunker moduel

        Args:
            file_path: the source file.
            mcs: max chunk size.
            seps: the list of separators.

        Returns:
            A list of tuple chunks.
        """
        chunker = PythonChunker(file_path)
        return (chunker.chunks(mcs, seps), chunker.raw_data)

    def chunk_meta_generate(
        self,
        seps: list[str],
        mcs: int = 2000
    ) -> None:
        """
        Generates the res dict.

        Args:
            seps: the list of separators.
            mcs: max_chunk_size parameter for the chunker.
        """
        # we will start with markdown files, then python files
        self.chunk_meta['chunks'] = {}
        for file in tqdm(self.markdown_files,
                              desc="Chunk Metadata (Markdown files)"):
            chunks, text = self.markdown_chunks(
                file,
                mcs,
                seps
            )
            for c in chunks:
                self.chunk_meta['chunks'][f'{file}::{c[0]}_{c[-1]}'] = {}
                tokens = tokenizer(c, text)
                self.chunk_meta['chunks'][f'{file}::{c[0]}_{c[-1]}']['file_path'] = file
                self.chunk_meta['chunks'][f'{file}::{c[0]}_{c[-1]}']['start'] = c[0]
                self.chunk_meta['chunks'][f'{file}::{c[0]}_{c[-1]}']['end'] = c[-1]
                self.chunk_meta['chunks'][f'{file}::{c[0]}_{c[-1]}']['tokens'] = tokens

        for file in tqdm(self.python_files,
                              desc="Chunk Metadata (Python files)"):
            chunks, text = self.python_chunks(
                file,
                mcs,
                seps
            )
            for c in chunks:
                self.chunk_meta['chunks'][f'{file}::{c[0]}_{c[-1]}'] = {}
                tokens = tokenizer(c, text)
                self.chunk_meta['chunks'][f'{file}::{c[0]}_{c[-1]}']['file_path'] = file
                self.chunk_meta['chunks'][f'{file}::{c[0]}_{c[-1]}']['start'] = c[0]
                self.chunk_meta['chunks'][f'{file}::{c[0]}_{c[-1]}']['end'] = c[-1]
                self.chunk_meta['chunks'][f'{file}::{c[0]}_{c[-1]}']['tokens'] = tokens

    def postings_and_chunk_stats(self) -> None:
        """Building the inverted index."""
        for chunk_id, data in tqdm(self.chunk_meta['chunks'].items(),
                                        desc="Chunks stats and Postings"):
            self.chunk_stats[chunk_id] = len(data['tokens'])
            for token in data['tokens']:
                self.postings[token][chunk_id] += 1

        self.N = len(self.chunk_meta.get('chunks').keys())
        values = [v for v in self.chunk_stats.values()]
        self.avgdl = sum(values) / self.N

    def res_file(
        self,
        dir_name: str,
        chunk_meta_path: str,
        chunk_stats_path: str,
        postings_path: str,
        other_meta_data_path: str
    ) -> None:
        """Json dump the res into the output file."""
        # write the res into a file
        if not os.path.exists(dir_name):
            os.mkdir(dir_name)

        with open(chunk_meta_path, 'w') as f:
            json.dump(self.chunk_meta, f, indent=4)

        with open(chunk_stats_path, 'w') as f:
            json.dump(self.chunk_stats, f, indent=4)

        with open(postings_path, 'w') as f:
            json.dump(self.postings, f, indent=4)

        with open(other_meta_data_path, 'w') as f:
            raw = {"N": self.N, "avgdl": self.avgdl}
            json.dump(raw, f)

        msg = "Processed Files Created:"
        print(
            f"\n\n████████████████████ {msg} █████████████████████\n"
            )
        print(
            "chunk_meta file created at -> ",
            os.path.abspath(chunk_meta_path), "\n"
            )
        print(
            f"chunk_stats created at -> {os.path.abspath(chunk_stats_path)}\n"
            )
        print(
            f"postings created at -> {os.path.abspath(postings_path)}\n"
            )


if __name__ == "__main__":
    corpus_path = sys.argv[1]
    chunk_meta_path = sys.argv[2]
    chunk_stats_path = sys.argv[3]
    postings_path = sys.argv[4]
    mcs = int(sys.argv[-1])

    seps = ['\n\n', '\n', ' ']

    index = Indexer(corpus_path)
    index.chunk_meta_generate(seps, mcs)
    index.postings_and_chunk_stats()
    index.res_file(
        chunk_meta_path,
        chunk_stats_path,
        postings_path
    )
