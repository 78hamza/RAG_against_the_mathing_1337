from sentence_transformers import SentenceTransformer
import numpy as np
from typing import Any
import json
import os
from tqdm import tqdm


class EmbeddedIndexer:
    def __init__(
        self,
        embedding_model_name: str,
        chunk_meta: dict[str, dict[str, Any]],
        output_directory: str
    ) -> None:
        self.model_name: str = embedding_model_name
        self.model: SentenceTransformer = self.load_model
        self.chunks: dict[str, dict[str, dict[str, Any]]] = chunk_meta
        self.output_director: str = output_directory

    @property
    def load_model(self) -> SentenceTransformer:
        """
        Loads the embeddings model.

        Returns:
            SentenceTransformer model.
        """

        model: SentenceTransformer = SentenceTransformer(self.model_name)
        return model

    def load_text(
        self,
        chunk_file_path: str,
        start: int,
        end: int
    ) -> str:
        """Loads the chunk text"""
        with open(chunk_file_path, 'r') as f:
            data = f.read()

        return data[start:end]

    def embed(self, chunk: str) -> np.ndarray:
        """
        Embeds the chunk into a list of floats representing it as a vector

        Returns:
            A list of floats as vector
        """
        return self.model.encode(chunk)

    def index(self) -> None:
        """
        Loop over the chunks by chunk_id and embed each chunk.
        Then we write the results into output directory.
        """
        res: dict[str, list[float]] = {}

        for ch_id, v in tqdm(self.chunks['chunks'].items(),
            desc="Chunks Embeddings"
        ):
            file_path: str = v['file_path']
            start: int = v['start']
            end: int = v['end']
            chunk_text = self.load_text(
                file_path,
                start,
                end
            )
            print(chunk_text)
            exit()
            embedded_list = self.embed(chunk_text)
            res[ch_id] = embedded_list.tolist()

        # write the results
        with open(
            os.path.join(self.output_director,
                "embedded_index.json"),
            'w'
        ) as f:
            json.dump(res, f, indent=4)


if __name__ == "__main__":
    model_name = "sentence-transformers/all-MiniLM-L6-v2"
    output_directory = "data/processed"
    chunk_meta_path = "data/processed/chunk_meta.json"
    indexer = EmbeddedIndexer(
        model_name,
        chunk_meta_path,
        output_directory
    )

    indexer.index()
