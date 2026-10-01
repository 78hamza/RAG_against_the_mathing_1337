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
        chunk_meta_path: str,
        output_directory: str
    ) -> None:
        self.model_name: str = embedding_model_name
        self.chunk_meta_path: str = chunk_meta_path
        self.model: SentenceTransformer = self.load_model
        self.chunks: dict[str, dict[str, dict[str, Any]]] = self.load_chunks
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

    @property
    def load_chunks(self) -> dict[str, dict[str, dict[str, Any]]]:
        """
        Loads the chunks from chunk_meta file.

        Returns:
            A json ready dictionary.
        """
        with open(self.chunk_meta_path, 'r') as f:
            data = json.load(f)

        return data

    def load_text(self, chunk_file_path: str) -> str:
        """Loads the chunk text"""
        with open(chunk_file_path, 'r') as f:
            data = f.read()

        return data

    def embed(self, chunk: str) -> np.ndarray:
        """
        Embeds the chunk into a list of floats representing it as a vector

        Returns:
            A list of floats as vector
        """
        embedded_list = self.model.encode(chunk).tolist() 
        return np.array(embedded_list)

    def index(self) -> None:
        """
        Loop over the chunks by chunk_id and embed each chunk.
        Then we write the results into output directory.
        """
        res: dict[str, list[float]] = {}

        for ch_id, v in tqdm(self.chunks['chunks'].items(),
            desc="Chunks Embeddings"):
            file_path = v['file_path']
            chunk_text = self.load_text(file_path)
            embedded_list = self.embed(chunk_text)
            res[ch_id] = embedded_list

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
