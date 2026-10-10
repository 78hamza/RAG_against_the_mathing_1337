from sentence_transformers import SentenceTransformer
import numpy as np


from typing import Any
import json
import os
from tqdm import tqdm


class EmbeddedIndexer:
    def __init__(
        self,
        embedding_model: SentenceTransformer,
        chunk_meta: dict[str, dict[str, Any]],
        output_directory: str
    ) -> None:
        self.model = embedding_model
        self.chunks: dict[str, dict[str, dict[str, Any]]] = chunk_meta
        self.output_director: str = output_directory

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
        vector: np.ndarray = self.model.encode(chunk)
        return vector

    def index(self) -> None:
        """
        Loop over the chunks by chunk_id and embed each chunk.
        Then we write the results into output directory.
        """
        res: dict[str, list[float]] = {}

        for ch_id, v in tqdm(
            self.chunks['chunks'].items(),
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
            embedded_list = self.embed(chunk_text)
            res[ch_id] = embedded_list.tolist()

        # write the results
        with open(
            os.path.join(
                self.output_director,
                "embedded_index.json"
            ),
            'w'
        ) as f:
            json.dump(res, f, indent=4)
