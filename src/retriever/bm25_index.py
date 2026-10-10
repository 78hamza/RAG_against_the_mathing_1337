"""
The retriever program, where base on a query we return a final top-k retrieved
sources for that specific query from our knowledge base.

now the main algorithm to calculate the scores:
so now we have to find that most k documents that we can retrieve so to this
we need for the terms we have in the query we calculate the sum of scores
per document across the terms
"""


import math
from typing import Any
from collections import defaultdict


from src.index.tokenizer.tokenizer import tokenizer


class Retriever:
    def __init__(
        self,
        query: str,
        chunk_meta: dict[str, dict[str, Any]],
        chunk_stats: dict[str, int],
        postings: dict[str, dict[str, int]],
        N: int,
        avgdl: float,
        k1: float,
        b: float,
    ) -> None:
        self.query: str = query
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

    def calculate_bm25_term_score(
        self,
        term: str,
        chunk_id: str,
        tf: float
    ) -> float:
        """Calculate the BM25 score for a specific chunk"""
        df = len(self.postings[term])
        dl = len(
            self.chunk_meta['chunks'][chunk_id]['tokens']
        )

        idf = math.log(1 + (self.N - df + 0.5) / (df + 0.5))
        rsv: float = idf * (
            tf * (self.k1 + 1)
            / (tf + self.k1 * (1 - self.b + self.b * (dl/self.avgdl)))
        )

        return rsv

    def bm25_search(self, top_k: int) -> list[dict[str, float]]:
        # chunk_id -> score
        scores: dict[str, float] = defaultdict(int)
        for term in self.query_terms:
            if term not in self.postings:
                continue
            for chunk_id, tf in self.postings[term].items():
                term_score = self.calculate_bm25_term_score(
                    term, chunk_id, tf
                )
                scores[chunk_id] += term_score
        sorted_scores = dict(
            sorted(
                scores.items(),
                key=lambda item: item[1],
                reverse=True
            )
        )

        res: list[dict[str, float]] = []
        for doc, score in sorted_scores.items():
            raw: dict[str, float] = {doc: round(score, 3)}
            res.append(raw)

        return res[:top_k]
