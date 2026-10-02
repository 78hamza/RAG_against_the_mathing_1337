from sentence_transformers import SentenceTransformer
import numpy as np
import json


class SemanticSearch:
    def __init__(
        self,
        embedded_model_name: str,
        embedded_index_path: str
    ) -> None:
        self.model_name: str = embedded_model_name
        self.embedded_index_path: str = embedded_index_path
        self.model: SentenceTransformer = self.load_model
        self.embedded_index: dict[str, np.ndarray] = self.load_embedded_index

    @property
    def load_model(self) -> SentenceTransformer:
        """
        Loads the embeddings model.

        Returns:
            SentenceTransformer model.
        """

        model: SentenceTransformer = SentenceTransformer(self.model_name)
        return model

    @property
    def load_embedded_index(self) -> dict[str, np.ndarray]:
        """
        Loads the embedded index for the corpus,
        for similarity calculations

        Returns:
            The actual index in dict object.
        """
        with open(self.embedded_index_path, 'r') as f:
            data = json.load(f)

        return data

    def cosine_sim_score(
        self,
        embedded_query_vec: np.ndarray, 
        vector: np.ndarray
    ) -> float:
        cosine_similarity: float = np.dot(embedded_query_vec, vector) / (
            vector.size + embedded_query_vec.size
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
 
        embedded_query_vec: np.ndarray = self.model.encode(query)
        for ch_id, vec in self.embedded_index.items():
            np_vec: np.ndarray = np.array(vec)
            cosine_similarity: float = self.cosine_sim_score(embedded_query_vec, np_vec)
            scores[ch_id] = cosine_similarity

        sorted_scores: dict[str, float] = dict(
            sorted(scores.items(), key=lambda item: item[1]),
            reverse=True
        )
        for v in sorted_scores.values():
            if v > 0:
                print(True)
                exit()
            else:
                continue
        exit()

        res: list[dict[str, float]] = []
        for doc, score in sorted_scores.items():
            raw: dict[str, float] = {doc: round(score, 3)}
            res.append(raw)

        return res[:top_k]
 

if __name__ == "__main__":
    import sys

    embedded_model_name: str = "sentence-transformers/all-MiniLM-L6-v2"
    embedded_index_path: str = sys.argv[1]
    query: str = sys.argv[2]
    top_k: int = int(sys.argv[3])

    semantic_search = SemanticSearch(embedded_model_name,
        embedded_index_path)

    retrieved_snippets = semantic_search.semantic_search(query, top_k)

    print(retrieved_snippets)
