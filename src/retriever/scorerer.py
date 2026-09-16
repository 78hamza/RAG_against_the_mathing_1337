"""
The retriever program, where base on a query we return a final top-k retrieved
sources for that specific query from our knowledge base.
"""


from ast import Pass
import os
import sys
import math
from typing import Any


from data.process.test import term_postings
from src.index.tokenizer.tokenizer import tokenizer


class Retriever:
    def __init__(
        self,
        query: str,
        top_k: int,
        chunk_meta: dict[str, dict[str, Any]],
        chunk_stats: dict[str, int],
        postings: dict[str, dict[str, int]],
        N: int,
        avgdl: float,
        k1: float,
        b: float,
    ) -> None:
        self.query: str = query
        self.top_k: int = top_k 
        self.chunk_meta: dict[str, dict[str, Any]] = chunk_meta
        self.chunk_stats: dict[str, int] = chunk_stats
        self.postings: dict[str, dict[str, int]] = postings
        self.N: int = N
        self.avgdl: float = avgdl
        self.k1: float = k1
        self.b: float = b
        self.query_terms: list[str] = self.get_query_terms

    @property
    def get_query_terms(self) -> list[str]:
        # we need to tokenized first
        tokens = tokenizer(
            (0, len(self.query)),
            self.query
        )
 
        return tokens

    def score(
        self,
        tf: float,
        df: float,
    ) -> Any:
        """Calculate the BM25 score for a specific chunk"""
        res: float = math.log(self.N/df) * (
            tf * (self.k1 + 1) /
            self.k1 * (1 - self.b * (df/self.avgdl)) + tf
        )
        return res

    def aggregate_scores(self, *args) -> Any:
        scores: dict[str, int] = {}
        for term in self.query_terms:
            
            term_postings = self.postings[term]
            df = len(term_postings)
            for p in term_postings:
                tf = term_postings[p]
                score = self.score(tf, df)


if __name__ == "__main__":
    pass
