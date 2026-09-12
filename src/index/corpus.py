"""We get the corpus, the collection data that we need to process."""
# now i have to think i can get the corpus data, we need to know that the files that i need python and markdown file only
# so if we look at the corpus we have python file are located at data/raw/vllm*/vllm
# and the markdown files are in data/raw/vllm*/docs
# greate so we have two locations, we need to know also that we have to record the file paths for the indexer
# we need to know what we will give to this corpus getter and what it will produce
# we give the src files, which is knowen and located in the data/raw
# and it produces the chunks mapped with the source file where it getted -> dict[src_file: chunks]
# so here is the strategy of getting the corpus data;
# 1. locat the sources
# 2. start with python files, we loop over the files under vllm directory
# 3. for each file we chunks it and append it to the container that we gonna return
# 4. and we do the same thing for the markdown files

# so we need to know the methods that we gonna needs for this mission:
# -> 

import sys
import os
import json
from typing import Any


from src.index.chunker.docs_chunker import MarkdownChunker
from src.index.chunker.python_chunker import PythonChunker
from src.index.tokenizer import tokenizer


class Corpus:
    def __init__(self, corpus_path: str) -> None:
        self.corpus_path = corpus_path
        self.res: dict[str, dict[str, Any]]
        self.markdown_files: list[str] = self.load_markdown_files
        self.python_files: list[str] = self.load_python_files

       
    @property
    def load_markdown_files(self) -> list[str]:
        """
        Loads all the markdown files from the data collection.

        Here i will choose files in the root directory, and
        the files under the docs directory.

        Returns:
            A list of absolute file paths.
        """
        res: list[str] = []

        root_files = os.listdir(self.corpus_path)
        docs_path = os.join(self.corpus_path, 'docs')
        docs_fils = os.walk(docs_path)

        for file in root_files:
            res.append(os.path.join(self.corpus_path, file))

        for i in docs_fils:
            path = os.path.join(i[0], i[-1])
        return res

    @property
    def load_python_files(self) -> list[str]:
        """
        Loads all the python files from the data collection.

        Returns:
            A list of absolute file paths.
        """
        res: list[str] = []
        files_elements = os.walk(self.corpus_path)

        for i in files_elements:
            files = i[-1]
            for file in files:
                _, extension = os.path.splitext(file)
                if extension.lower() == ".py":
                    res.append(os.path.abspath(file))
        return res

    def markdown_chunks(
        self,
        file_path: str,
        mcs: int,
        seps: list[str]
    ) -> list[tuple[int, int]]:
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
        return chunker.chunks(mcs, seps)

    def python_chunks(
        self,
        file_path: str,
        mcs: int,
        seps: list[str]
    ) -> list[tuple[int, int]]:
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
        return chunker.chunks(mcs, seps)

    def get_chunks_tokenize(self):
        pass

    def generate_res(self):
        pass

    def generate(self, dest: str) -> None:
        """
        Generate the output file of chunking and tokenizing the corpus.

        Args:
            dest: the destination path.
        """
        try:
            with open(dest, 'w+') as f:
                json.dump(self.res, f)
        except (
            PermissionError,
            FileNotFoundError,
            FileExistsError
        ) as e:
            raise ValueError(e)


if __name__ == "__main__":
    corpus_path = sys.argv[1]
    res = os.walk(corpus_path)
    print(res, type(res))