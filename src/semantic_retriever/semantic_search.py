from sentence_transformers import SentenceTransformer
import numpy as np
import json


class SemanticSearch:
    def __init__(
        self,
        embedded_model: SentenceTransformer,
        embedded_index: dict[str, list[np.ndarray]]
    ) -> None:
        self._model: SentenceTransformer = embedded_model
        self.embedded_index: dict[str, np.ndarray] = embedded_index

    def cosine_sim_score(
        self,
        embedded_query_vec: np.ndarray,
        vector: np.ndarray
    ) -> float:
        if embedded_query_vec.shape[0] != vector.shape[0]:
            raise ValueError(
                "Dimension mismatch! Query is"
                f" {embedded_query_vec.shape[0]}d, "
                "but indexed doc vector is"
                f"{vector.shape[0]}d. "
                "You need to regenerate your index with the new model."
            )

        cosine_similarity: float = np.dot(embedded_query_vec, vector) / (
            np.linalg.norm(embedded_query_vec) * np.linalg.norm(vector)
        )
        return cosine_similarity

    def semantic_search(
        self,
        query: str,
        top_k: int
    ) -> list[dict[str, float]]:
        """
        Semantic searching (cosine similarity) over the query
        and the indexed resources (chunks).

        Args:
            query: The user query (question)

        Returns:
            A list of tuples relevent snippets
            (chunk_id) with their scores
        """
        scores: dict[str, float] = {}

        embedded_query_vec: np.ndarray = self._model.encode(query)
        for ch_id, vec in self.embedded_index.items():
            np_vec: np.ndarray = np.array(vec)
            cosine_similarity: float = self.cosine_sim_score(
                embedded_query_vec, np_vec
                )
            scores[ch_id] = cosine_similarity

        sorted_scores: dict[str, float] = dict(
            sorted(scores.items(), key=lambda item: item[1],
                   reverse=True
                   )
        )

        res: list[dict[str, float]] = []
        for doc, score in sorted_scores.items():
            raw: dict[str, float] = {doc: round(score, 3)}
            res.append(raw)

        return res[:top_k]
