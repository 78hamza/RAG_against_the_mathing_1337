"""
The program entry point where we get the arguments from the terminal
against this required arguments:
    [index, search, search_datase, answer, answer_datase, evaluate]
and these flags:
    [--max_chunk_siz, --k, --dataset_pat, --save_directory,
        --student_search_results_pat, --student_search_results_path]

Explaining each flag:
- index: ingest data/raw/ and build the index under data/processed.
    `index --max_chunk_size <int>`
- search <query>: return the top-k sources from a single query.
    `search <query> --k <int>`
- search_dataset: run search over a whle dataset and wrtie a
StudentSearchResults json file.
    `search_dataset --dataset_path <path> --k <int> --save_directory <dir>`
- answer: answer a single query using the retrieved context.
    `<query> --k <int>`
- answer_dataset: generate answers for a dataset, producing a
StudentSearchResultsAndAnswer json file.
    `answer_dataset --student_search_results_path <path>
    --save_directory <dir>`
- evaluate: Report your own recall@k against a ground-truth dataset,
for your own testing.
    `evaluate --student_search_results_path <path> --dataset_path <path>`

"""


from src.index.indexer import Indexer
from src.retriever.scorerer import Retriever
import src.DataModels as dm


from enum import Enum
import json
import fire
import os


class FactoryFiles(Enum):
    CORPUS_PATH: str = "data/raw/vllm-0.10.1"
    PROCESSED_PATH: str = "data/processed"
    CHUNK_META_PATH: str = "data/processed/chunk_meta.json"
    CHUNK_STATS_PATH: str = "data/processed/chunk_stats.json"
    POSTINGS_PATH: str = "data/processed/postings_list.json"
    OTHER_META_DATA_PATH: str = "data/processed/other_meta_data.json"

    DATASET_PATH: str = "data/datasets/UnansweredQuestions"
    SAVE_DIRECTORY: str = "data/output/search_results/"

    SEPS: list[str] = ['\n\n', '\n', ' ']
    K1: float = 1.2
    B: float = 0.75


class MyCLI:
    def index(self, max_chunk_size: int) -> None:
        """
        ingest data/raw and build the index under data/processed

        Args:
            max_chunk_size: the max size of a chunk.
        """
        corpus_path = "data/raw/vllm-0.10.1"
        indexer = Indexer(corpus_path)
    
        indexer.chunk_meta_generate(
            FactoryFiles.SEPS.value,
            max_chunk_size
            )
    
        indexer.postings_and_chunk_stats()
    
        indexer.res_file(
            FactoryFiles.PROCESSED_PATH.value,
            FactoryFiles.CHUNK_META_PATH.value,
            FactoryFiles.CHUNK_STATS_PATH.value,
            FactoryFiles.POSTINGS_PATH.value,
            FactoryFiles.OTHER_META_DATA_PATH.value
        )
    
    
    def load_docs(self, meta_path, stats_path, positngs_path,
                other_meta_data_path) -> tuple[str, str, str, str]:
        """
        Loads the documents necessary.
        """
        with open(meta_path, 'r') as f:
            chunk_meta = json.load(f)
    
        with open(stats_path, 'r') as f:
            chunk_stats = json.load(f)
    
        with open(positngs_path, 'r') as f:
            postings = json.load(f)
    
        with open(other_meta_data_path, 'r') as f:
            other_meta_data = json.load(f)
    
        return (chunk_meta, chunk_stats, postings,
                other_meta_data)
    
    
    def search(self, query: str, k: int) -> list[dict[str, int]]:
        chunk_meta, chunk_stats, postings, N_and_avgdl = self.load_docs(
            FactoryFiles.CHUNK_META_PATH.value,
            FactoryFiles.CHUNK_STATS_PATH.value,
            FactoryFiles.POSTINGS_PATH.value,
            FactoryFiles.OTHER_META_DATA_PATH.value,
        )
    
        N, avgdl = N_and_avgdl.get("N"), N_and_avgdl.get("avgdl")
    
        retriever = Retriever(
            query,
            chunk_meta,
            chunk_stats,
            postings,
            N,
            avgdl,
            FactoryFiles.K1.value,
            FactoryFiles.B.value
        )
        scores = retriever.bm25_search(k)
        return scores

    def search_dataset(self, dataset_path: str,
        k: int, save_directory: str) -> None:
        """
        We run a search operation through a dataset.
        """
        if os.path.exists(dataset_path):
            input_path = dataset_path
        else:
            input_path = FactoryFiles.DATASET_PATH.value

        if os.path.exists(save_directory):
            output_path = save_directory
        else:
            output_path = FactoryFiles.SAVE_DIRECTORY.value

        os.listdir
        

    def answer_datase(self, student_search_results_pat: str,
        save_director: str) -> None:
            pass

    def evaluate(self, student_search_results_path: str,
        ataset_path: str) -> None:
            pass


def main():
    fire.Fire(MyCLI)


if __name__ == "__main__":
    main()
