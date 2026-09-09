import math


class Index:
    def __init__(self,
            document: str,
            corpus: dict[str, str],
            term: str,
            b: float = 0.75,
            k_1: float = 1.2
        ) -> None:
        self.d: str = document
        self.c: dict[str, str] = corpus
        self.t: str = term
        self.term_count_docs: int = 0
        self.k_1: float = k_1
        self.b: float = b

    @property
    def avgdl(self) -> int:
        s = 0
        for v in self.c.values():
            s += len(v)
        return s / len(self.c)

    def count_term_in_doc(self) -> int:
        """count the term occurence in the document."""
        res = 0
        for t in self.t.split():
            res += self.d.count(t)
        return res

    def count_term_in_all_docs(self) -> None:
        """count the occurence of the term in all documents."""
        for d, v in self.c.items():
            for t in self.t.split():
                if t in v:
                    self.term_count_docs += 1

    def tf_idf(self) -> float:
        """score by tf-idf method."""
        tf = self.count_term_in_doc() / len(self.d)
        self.count_term_in_all_docs()
        if not self.term_count_docs:
            return 0.0
        idf = math.log(len(self.c) / self.term_count_docs)

        score = tf * idf
        return score

    def bm25(self) -> float:
        """score by bm25"""
        idf = math.log(len(self.c) / self.count_term_in_doc)
        tf = self.count_term_in_doc() / len(self.d)
        tf = (tf * (self.k_1 + 1)/(tf + self.k_1 * (1 - b + b * (len(self.c) / self.avgdl))))
        bm25 = idf * tf

        return bm25
