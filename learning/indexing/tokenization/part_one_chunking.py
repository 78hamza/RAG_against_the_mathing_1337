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


from rag.src.index.chunker.docs_chunker import MarkdownChunker


import sys


class Tokenizer:
    def __init__(self, chunks: list[tuple[int, int]], raw_text: str) -> None:
        self.chunks: list[tuple[int, int]] = chunks
        self.raw_text: str = raw_text

    def chunk_tokenize(self, chunk: tuple[int, int], seps: list[str]) -> list[str]:
        """Retursn a list of tokens per chunk in the chunks list."""
        c_text = self.raw_text[chunk[0]:chunk[1]]

        for sep in seps:
            c_text =  
        
        

    def normalize(self):
        pass

    def chunks_tokenizer(self) -> dict[str, Any]:
        pass