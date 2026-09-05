# alright the task now is
# we have chunks right so we need we take only one document and chunk it,
# then tokenize each chunk
# and waht we to return is a json document includes
# the chunk size, start and end indices and the list of tokens of each chunk
# in tokenization this is my approach:
#   - remove and throws the [',', '.', '_', ':']
#   - throws the high frequencie tokens like 'the', 'and', 'is', etc (this part is like the normalization)
#   - in this example we will work only with markdwon files
from typing import Any
import re


from rag.src.index.chunker.docs_chunker import MarkdownChunker


import sys


class Tokenizer:
    def __init__(self, chunks: list[tuple[int, int]], raw_text: str) -> None:
        self.chunks: list[tuple[int, int]] = chunks
        self.raw_text: str = raw_text

    def chunk_tokenize(self, chunks: list[tuple[int, int]]) -> list[str]:
        """Retursn a list of tokens per chunk in the chunks list."""
        res: dict[str, Any] = {}

        # i can only use the regex for this problem
        res['chunk'] = {}
        for c in chunks:
            txt = self.raw_text[c[0]:c[1]]
            tokens = re.findall(r'[a-zA-Z0-9]', txt)
            res['chunk']['tokens'] = tokens
            res['chunk']['start'] = c[0]
            res['chunk']['end'] = c[1]




    def normalize(self):
        pass

    def chunks_tokenizer(self) -> dict[str, Any]:
        pass


{
    chunk: {
        tokens: [],
        start: value,
        end: value
    },
    ...
}
