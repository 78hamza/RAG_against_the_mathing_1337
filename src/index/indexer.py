# """We get the corpus, the collection data that we need to process."""
# # now i have to think i can get the corpus data, we need to know that the files that i need python and markdown file only
# # so if we look at the corpus we have python file are located at data/raw/vllm*/vllm
# # and the markdown files are in data/raw/vllm*/docs
# # greate so we have two locations, we need to know also that we have to record the file paths for the indexer
# # we need to know what we will give to this corpus getter and what it will produce
# # we give the src files, which is knowen and located in the data/raw
# # and it produces the chunks mapped with the source file where it getted -> dict[src_file: chunks]
# # so here is the strategy of getting the corpus data;
# # 1. locat the sources
# # 2. start with python files, we loop over the files under vllm directory
# # 3. for each file we chunks it and append it to the container that we gonna return
# # 4. and we do the same thing for the markdown files

# # so we need to know the methods that we gonna needs for this mission:
# # -> 

import logging
import sys
import os
import json
from typing import Any


from src.index.chunker.docs_chunker import MarkdownChunker
from src.index.chunker.python_chunker import PythonChunker
from src.index.tokenizer.tokenizer import tokenizer


class Indexer:
    def __init__(self, corpus_path: str) -> None:
        self.corpus_path = corpus_path
        self.res: dict[str, dict[str, Any]] = {}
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

    def generate(
        self,
        output_path: str,
        seps: list[str],
        mcs: int=2000
    ) -> None:
        # we will start with markdown files, then python files
        self.res['chunks'] = {}
        for file in self.markdown_files:
            chunks, text = self.markdown_chunks(
                file,
                mcs,
                seps
            )
            for c in chunks:
                self.res['chunks'][f'{file}::{c[0]}_{c[-1]}'] = {}
                tokens = tokenizer(c, text)
                self.res['chunks'][f'{file}::{c[0]}_{c[-1]}']['file_path'] = file
                self.res['chunks'][f'{file}::{c[0]}_{c[-1]}']['start'] = c[0]
                self.res['chunks'][f'{file}::{c[0]}_{c[-1]}']['end'] = c[-1]
                self.res['chunks'][f'{file}::{c[0]}_{c[-1]}']['tokens'] = tokens

        for file in self.python_files:
            chunks, text = self.python_chunks(
                file,
                mcs,
                seps
            )
            for c in chunks:
                self.res['chunks'][f'{file}::{c[0]}_{c[-1]}'] = {}
                tokens = tokenizer(c, text)
                self.res['chunks'][f'{file}::{c[0]}_{c[-1]}']['file_path'] = file
                self.res['chunks'][f'{file}::{c[0]}_{c[-1]}']['start'] = c[0]
                self.res['chunks'][f'{file}::{c[0]}_{c[-1]}']['end'] = c[-1]
                self.res['chunks'][f'{file}::{c[0]}_{c[-1]}']['tokens'] = tokens

        # write the res into a file
        if not os.path.exists('data/process'):
            os.mkdir('data/process')

        with open(output_path, 'w') as f:
            json.dump(self.res, f, indent=4)

        print(f"the file created at: {os.path.abspath(output_path)}")


if __name__ == "__main__":
    corpus_path = sys.argv[1]
    output_path = sys.argv[2]
    mcs = int(sys.argv[3])

    seps = ['\n\n', '\n', ' ']

    index = Indexer(corpus_path)
    index.generate(output_path, seps, mcs)
