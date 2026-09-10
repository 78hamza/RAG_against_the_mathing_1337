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
from typing import Any


def get_corpus(href: str) -> dict[Any, Any]:
    res: dict[Any, Any] = {}


    return res


if __name__ == "__main__":
    corpus_path = sys.argv[1]
    res = os.walk(corpus_path)
    print(res, type(res))