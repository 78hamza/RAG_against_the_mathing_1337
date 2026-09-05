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
import uuid


from src.index.chunker.docs_chunker import MarkdownChunker


import sys


class Tokenizer:
    def __init__(self, chunks: list[tuple[int, int]], raw_text: str) -> None:
        self.chunks: list[tuple[int, int]] = chunks
        self.raw_text: str = raw_text

    def chunk_tokenize(self) -> dict[str, Any]:
        """Retursn a list of tokens per chunk in the chunks list."""
        res: dict[str, Any] = {}

        # i can only use the regex for this problem
        for c in self.chunks:
            id = uuid.uuid4()
            res[f'chunk_{id}'] = {}
            txt = self.raw_text[c[0]:c[1]]
            tokens = re.findall(r'[a-zA-Z0-9]+', txt)
            res[f'chunk_{id}']['tokens'] = tokens
            res[f'chunk_{id}']['start'] = c[0]
            res[f'chunk_{id}']['end'] = c[1]

        return res


    def normalize(self):
        # alright now after we have a list of tokens, we need now to normalizae them
        # so when it comes for searching and BM25 we will have greate scores
        # so i need to set some of rules
        # first we need to understand this step:
            # 
        pass


if __name__ == "__main__":
    print(" This is my first tokenizer now usiign the re module ")
    
    file_path = sys.argv[1]
    mcs = sys.argv[2]

    seps = ["\n\n", "\n", " "]

    chunker = MarkdownChunker(file_path)
    chunks = chunker.chunks(int(mcs), seps)

    tokenizer = Tokenizer(chunks, chunker.raw_data)
    res = tokenizer.chunk_tokenize()
    print(res)