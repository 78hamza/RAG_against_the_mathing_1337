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

The philosophie here for files management:
    We have files created at developement and other files provided from
    the user or the CLI.
    generally for the dataset files and the corpus data are created and
    accessed during the run time, for the commands like search_data or
    answer_dataset, these files are user responsability to manage them.
"""
from json.decoder import JSONDecodeError


from src.index.indexer import Indexer
from src.index.embeddings.embedded_index import EmbeddedIndexer
from src.retriever.bm25_index import Retriever
from src.semantic_retriever.semantic_search import SemanticSearch
from src.hybrid_retriever.h_retriever import hybrid_retriever
from src.augumentation.augument import augument
from src.generation.generate import generate


from src.schemas.minimal_source import MinimalSource
from src.schemas.answered_and_unanswered import (
    AnsweredQuestion,
    UnansweredQuestion
)
from src.schemas.minimal_search_result_and_minimal_answer import (
    MinimalSearchResults
)
from src.schemas.rag_dataset import RagDataset
from src.schemas.student_search_result import StudentSearchResults
from src.schemas.student_search_result_and_answer import (
    StudentSearchResultsAndAnswer
)
from src.schemas.minimal_search_result_and_minimal_answer import (
    MinimalAnswer
)
from src.eval.rag_metrics import rag_metrics_recall


from transformers import AutoModelForCausalLM, AutoTokenizer
from sentence_transformers import SentenceTransformer
import fire
import re
from tqdm import tqdm
from enum import Enum
import json
import os
from typing import Any, cast
import numpy as np


class FactoryFiles(Enum):
    CORPUS_PATH = "data/raw/vllm-0.10.1"
    PROCESSED_PATH = "data/processed"
    CHUNK_META_PATH = "data/processed/chunk_meta.json"
    CHUNK_STATS_PATH = "data/processed/chunk_stats.json"
    POSTINGS_PATH = "data/processed/postings_list.json"
    OTHER_META_DATA_PATH = "data/processed/other_meta_data.json"
    EMBEDDED_INDEX_PATH = "data/processed/embedded_index.json"

    K1 = 1.2
    B = 0.75

    MODEL = "Qwen/Qwen3-0.6B"
    EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
    MAX_NEW_TOKENS = 500


def load_docs(
    meta_path: str,
    stats_path: str,
    positngs_path: str,
    other_meta_data_path: str
) -> tuple[Any, Any, Any, Any]:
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


def load_chunk_meta(chunk_meta_path: str) -> dict[str, dict[str, Any]]:
    with open(chunk_meta_path, 'r') as f:
        chunk_meta: dict[str, dict[str, Any]] = json.load(f)
    return chunk_meta


def students_question_answer(
        llm: AutoModelForCausalLM,
        tokenizer: AutoTokenizer,
        messages: list[dict[str, str]]
) -> str:
    input_ids = tokenizer.apply_chat_template(
        messages,
        add_generation_prompt=True,
        return_tensors="pt"
    )['input_ids']

    input_length = input_ids.shape[1]
    output_ids = llm.generate(
        input_ids,
        max_new_tokens=FactoryFiles.MAX_NEW_TOKENS.value
    )

    decoded_output = tokenizer.batch_decode(
        output_ids[:, input_length:],
        skip_special_tokens=True
    )

    res = [
        re.sub(r'<think>.*?</think>', '',
               text, flags=re.DOTALL).strip()
        for text in decoded_output
    ]
    return " ".join(res)


def load_text(file_path: str, start: int, end: int) -> str:
    with open(file_path, 'r') as f:
        data = f.read()

    return data[start:end]


def load_chunks_text(
    relevent_chunks: list[dict[str, float]],
    chunk_meta: dict[str, dict[str, Any]]
) -> list[str]:
    res: list[str] = []

    for sn in relevent_chunks:
        x = [(s, v) for s, v in sn.items()]
        ch_id = x[0][0]
        file_path = chunk_meta['chunks'][ch_id].get('file_path')
        start = chunk_meta["chunks"][ch_id].get('start')
        end = chunk_meta["chunks"][ch_id].get('end')
        text = load_text(file_path, start, end)
        res.append(text)

    return res


def load_embedded_index(
    embedded_index_path: str
) -> dict[str, list[np.ndarray]]:
    with open(embedded_index_path, 'r') as f:
        data: dict[str, list[np.ndarray]] = json.load(f)
    return data


def student_load_chunks(
    retrieved_sources: list[MinimalSource]
) -> list[str]:
    """Loads the chunks text from the MinimalSource model"""
    res: list[str] = []

    for ms in retrieved_sources:
        text = load_text(
            ms.file_path,
            ms.first_character_index,
            ms.last_character_index
        )
        res.append(text)

    return res


def semantic_search(
        searcher: SemanticSearch,
        query: str,
        top_k: int
) -> list[dict[str, float]]:
    return searcher.semantic_search(query, top_k)


class Main:
    def __init__(
        self,
        model_name: str = FactoryFiles.MODEL.value,
        embedding_model_name: str = FactoryFiles.EMBEDDING_MODEL.value
    ) -> None:
        self.model: str = model_name
        self.embedding_model_name: str = embedding_model_name
        self._llm: AutoModelForCausalLM | None = None
        self._embedding_model: SentenceTransformer | None = None
        self._tokenizer: AutoTokenizer | None = None
        self.chunk_meta: dict[str, dict[str, Any]] = {}
        self.embedded_index: dict[str, list[np.ndarray]] = {}

    @property
    def load_chunk_meta(self) -> dict[str, dict[str, Any]]:
        if not self.chunk_meta:
            self.chunk_meta = load_chunk_meta(
                FactoryFiles.CHUNK_META_PATH.value
            )
        return self.chunk_meta

    @property
    def load_embedded_index(self) -> dict[str, list[np.ndarray]]:
        if not self.embedded_index:
            self.embedded_index = load_embedded_index(
                FactoryFiles.EMBEDDED_INDEX_PATH.value
            )
        return self.embedded_index

    @property
    def load_llm(self) -> AutoModelForCausalLM:
        if not self._llm:
            self._llm = AutoModelForCausalLM.from_pretrained(self.model)
        return self._llm

    @property
    def load_embedded_model(self) -> SentenceTransformer:
        if not self._embedding_model:
            embedding_model: SentenceTransformer = SentenceTransformer(
                self.embedding_model_name
            )
            self._embedding_model = embedding_model
        return self._embedding_model

    @property
    def load_tokenizer(self) -> AutoTokenizer:
        if not self._tokenizer:
            self._tokenizer = AutoTokenizer.from_pretrained(self.model)
        return self._tokenizer

    def index(self, max_chunk_size: int, embedded: bool = False) -> str:
        """
        ingest data/raw and build the index under data/processed

        Args:
            max_chunk_size: the max size of a chunk.
        """
        SEPS: list[str] = ['\n\n', '\n', ' ']

        if max_chunk_size <= 0:
            raise ValueError(
                "max_chunk_size must be positive valide integer up to 0!"
            )

        if not os.path.exists(FactoryFiles.CORPUS_PATH.value):
            raise FileExistsError(
                f"Path: <{FactoryFiles.CORPUS_PATH.value}> Not exist. "
                "Create the Knowledge-base first then index!"
            )

        if not os.path.exists(FactoryFiles.PROCESSED_PATH.value):
            os.makedirs(FactoryFiles.PROCESSED_PATH.value)

        corpus_path, processed_path = (
            FactoryFiles.CORPUS_PATH.value,
            FactoryFiles.PROCESSED_PATH.value
        )
        indexer = Indexer(corpus_path)

        indexer.chunk_meta_generate(
            SEPS,
            max_chunk_size
        )

        indexer.postings_and_chunk_stats()

        indexer.res_file(
            processed_path,
            FactoryFiles.CHUNK_META_PATH.value,
            FactoryFiles.CHUNK_STATS_PATH.value,
            FactoryFiles.POSTINGS_PATH.value,
            FactoryFiles.OTHER_META_DATA_PATH.value
        )

        if embedded:
            chunk_meta: dict[str, dict[str, Any]] = (
                self.load_chunk_meta
            )
            embedded_model = self.load_embedded_model
            embedded_indexer = EmbeddedIndexer(
                embedded_model,
                chunk_meta,
                processed_path
            )
            embedded_indexer.index()

        if embedded:
            msg: str = "Indexing Done! with embedded indexes (bonus version!)"
        else:
            msg = "Indexing Done!"
        return (
            f"\n\n████████████████████ {msg} █████████████████████\n"
            f"Ingestion complete! Indices saved under {processed_path}"
        )

    def search(
        self,
        query: str,
        k: int,
        semantic: bool = False,
        hybrid: bool = False
    ) -> list[dict[str, float]]:
        """
        Return the top-k sources for a single query.

        Args:
            query: the actual user question.
            k: top_k snippets retrieved.

        Return:
            Retrieved snippets.
        """
        # handle the empty query
        if not query:
            raise ValueError(
                "Please enter a valid query."
                " Fill a question."
            )

        if k <= 0 or not isinstance(k, int):
            raise ValueError(
                f"k -> {k} is not valid. "
                "Please enter a positive integer!"
            )

        if semantic:
            if not os.path.exists(
                FactoryFiles.EMBEDDED_INDEX_PATH.value
            ):
                raise FileNotFoundError(
                    "Embedded indexing not processed yet. "
                    "Please do the embedding indexing first!"
                )
            embedded_model = self.load_embedded_model
            embedded_index: dict[str, list[np.ndarray]] = (
                self.load_embedded_index
            )

            searcher: SemanticSearch = SemanticSearch(
                embedded_model,
                embedded_index
            )
            return (
                semantic_search(
                    searcher,
                    query,
                    k
                )
            )

        indexed_paths: list[str] = [
            FactoryFiles.CHUNK_META_PATH.value,
            FactoryFiles.CHUNK_STATS_PATH.value,
            FactoryFiles.POSTINGS_PATH.value,
            FactoryFiles.OTHER_META_DATA_PATH.value
        ]
        for p in indexed_paths:
            if not os.path.isfile(p):
                raise FileNotFoundError(
                    f"File {p} Not found create it! "
                    "and index the corpus."
                )

            if not os.path.exists(p):
                raise FileExistsError(
                    f"Path: <{p}> Not exist. "
                    "Create it first then index!"
                )

        chunk_meta, chunk_stats, postings, N_and_avgdl = load_docs(
            FactoryFiles.CHUNK_META_PATH.value,
            FactoryFiles.CHUNK_STATS_PATH.value,
            FactoryFiles.POSTINGS_PATH.value,
            FactoryFiles.OTHER_META_DATA_PATH.value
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
        sparse_scores = retriever.bm25_search(k)

        if hybrid:
            if not os.path.exists(
                FactoryFiles.EMBEDDED_INDEX_PATH.value
            ):
                raise FileNotFoundError(
                    "Embedded indexing not processed yet. "
                    "Please do the embedding indexing first!"
                )

            hybrid_embedded_model = self.load_embedded_model
            hybrid_embedded_index: dict[str, list[np.ndarray]] = (
                self.load_embedded_index
            )

            hybrid_searcher: SemanticSearch = SemanticSearch(
                hybrid_embedded_model,
                hybrid_embedded_index
            )
            dense_scores: list[dict[str, float]] = (
                semantic_search(
                    hybrid_searcher,
                    query,
                    k
                )
            )
            return hybrid_retriever(
                sparse_scores,
                dense_scores,
                k
            )
        else:
            return sparse_scores

    def search_dataset(
        self,
        dataset_path: str,
        k: int,
        save_directory: str,
        semantic: bool = False,
        hybrid: bool = False
    ) -> str:
        """
        Run search over a whole dataset and write a
        StudentSearchResults JSON file.

        Args:
            dataset_path: the path of the dataset scope.
            k: top_k snippets retrieved.
            save_directory: the path to the save directory.
        """
        try:
            chunk_meta = self.load_chunk_meta
        except (FileNotFoundError, FileExistsError):
            raise NotImplementedError(
                "You must index first!"
                " Run command `index --max_chunk_size <value>`"
            )

        if os.path.exists(dataset_path):
            input_path = dataset_path
        else:
            raise FileNotFoundError(
                f"File {dataset_path} Not found."
            )

        if not save_directory:
            raise ValueError(
                "The save_directory field is empty."
                "Please provide one!"
            )

        if not os.path.exists(save_directory):
            os.makedirs(save_directory)

        output_path = os.path.join(
            save_directory,
            "student_search_result.json"
        )

        # loading the doc
        # the format should respect this form:
        #   "rag_questions": [
        # {
        #   "question_id": "189c8b8a-e59c-4fca-92ad-c02df42cbe40",
        #   "question": "What activation formats does the fused batched MoE layer return in vLLM?"  # noqa: E501
        # },

        with open(input_path, 'r') as f:
            questions = json.load(f)

        minimal_search_results: list[MinimalSearchResults] = []
        for question in tqdm(questions['rag_questions'],
                             desc="Search results building"):
            qu_id = question.get('question_id')
            query = question.get('question')

            snippets = self.search(query, k, semantic, hybrid)

            minimal_sources: list[MinimalSource] = []
            for sn in snippets:
                x = [(s, v) for s, v in sn.items()]
                ch_id = x[0][0]
                if ch_id not in chunk_meta['chunks']:
                    raise KeyError(
                        "chunk_id not found in the database."
                        "You must index again."
                    )
                file_path = chunk_meta['chunks'][ch_id].get('file_path')
                start = chunk_meta['chunks'][ch_id].get('start')
                end = chunk_meta['chunks'][ch_id].get('end')
                raw = {
                    "file_path": file_path,
                    "first_character_index": start,
                    "last_character_index": end
                }
                minimal_sources.append(MinimalSource(**raw))

            raw2 = {
                "question_id": qu_id,
                "question": query,
                "retrieved_sources": minimal_sources
            }
            minimal_search_results.append(MinimalSearchResults(**raw2))

        student_search_result = StudentSearchResults(
            search_results=minimal_search_results,
            k=k
        )

        # writing the save directory
        res: dict[str, Any] = {"search_results": []}

        for i in student_search_result.search_results:
            raw = {}
            raw['question_id'] = (
                i.question_id
            )
            raw['question'] = (
                i.question
            )
            raw_list = []
            for j in i.retrieved_sources:
                y = {
                    "file_path": j.file_path,
                    "first_character_index": j.first_character_index,
                    "last_character_index": j.last_character_index
                }
                raw_list.append(y)

            raw['retrieved_sources'] = (
                raw_list
            )
            res['search_results'].append(raw)

        res['k'] = student_search_result.k

        with open(output_path, 'w') as f:
            json.dump(res, f, indent=2)
        return f"Saved student_search_results to {output_path}"

    def answer(
        self,
        query: str,
        k: int,
        semantic: bool = False,
        hybrid: bool = False
    ) -> str:
        """
        Answer a single query using the retrieved context.

        Args:
            query: The user question.
            k: top_k for retrieved snippets.

        Returns:
            A string representing the answer.
        """
        try:
            chunk_meta = self.load_chunk_meta
        except FileNotFoundError:
            raise ValueError(
                "You must index first!"
                " Run command `index max_chunk_size`"
            )

        relevent_chunks = self.search(query, k, semantic, hybrid)

        chunks: list[str] = load_chunks_text(
            relevent_chunks,
            chunk_meta
        )

        llm = self.load_llm
        tokenizer = self.load_tokenizer

        messages = augument(
            query,
            chunks,
            tokenizer,
            llm.config.max_position_embeddings
        )

        answer: str = generate(
            llm,
            tokenizer,
            messages,
            FactoryFiles.MAX_NEW_TOKENS.value
        )

        return answer

    def answer_dataset(
        self,
        student_search_results_path: str,
        save_directory: str,
    ) -> str:
        """
        Generate answers for a dataset, producing a
        StudentSearchResultsAndAnswer
        JSON file

        Args:
            llm: LLM model for generation.
            tokenizer: LLM model tokenizer for encoding.
            message: Chat Template prompt.

        Returns:
            Successful message.
        """
        llm = self.load_llm
        tokenizer = self.load_tokenizer

        if os.path.exists(student_search_results_path):
            input_path = student_search_results_path
        else:
            raise FileNotFoundError(
                f"File {student_search_results_path} Not found."
            )

        if not save_directory:
            raise ValueError(
                "The save_directory field is empty."
                "Please provide one!"
            )

        if not os.path.exists(save_directory):
            os.makedirs(save_directory)

        output_path = os.path.join(
            save_directory,
            "student_search_answer_result.json"
        )

        # load questions
        with open(input_path, 'r') as f:
            student_search_result = StudentSearchResults(
                **json.load(f)
            )

        search_results = student_search_result.search_results
        minimal_search_answers: list[MinimalAnswer] = []
        for msr in tqdm(search_results,
                        desc="Students search results and answer"):
            qu_id = msr.question_id
            query = msr.question
            retrieved_sources = msr.retrieved_sources
            chunks: list[str] = student_load_chunks(retrieved_sources)
            messages = augument(
                query,
                chunks,
                tokenizer,
                llm.config.max_position_embeddings
            )

            answer = students_question_answer(
                llm,
                tokenizer,
                messages
            )

            minimal_answer = MinimalAnswer(
                question_id=qu_id,
                question=query,
                retrieved_sources=retrieved_sources,
                answer=answer
            )
            minimal_search_answers.append(minimal_answer)

        st_search_results_and_answer = StudentSearchResultsAndAnswer(
            search_results=minimal_search_answers,
            k=student_search_result.k
        )

        # write the result
        res: dict[str, Any] = {"search_results": []}

        for i in st_search_results_and_answer.search_results:
            raw: dict[str, Any] = {}
            raw['question_id'] = (
                i.question_id
            )
            raw['question'] = (
                i.question
            )

            raw_list = []
            for j in i.retrieved_sources:
                y = {
                    "file_path": j.file_path,
                    "first_character_index": j.first_character_index,
                    "last_character_index": j.last_character_index
                }
                raw_list.append(y)

            raw['retrieved_sources'] = (
                raw_list
            )
            raw['answer'] = i.answer
            res['search_results'].append(raw)

        res['k'] = st_search_results_and_answer.k

        with open(output_path, 'w') as f:
            json.dump(res, f, indent=2)

        return (
            "Saved student_search_results_and_answer "
            f"to {output_path}"
        )

    def evaluate(
        self,
        student_search_results_path: str,
        dataset_path: str
    ) -> None:
        """
        Report your own recall@k against a ground-truth dataset,
        for your own testing.

        Args:
            student_search_results_path: student search results file
            path.
            dataset_path: dataset path.
        """
        if os.path.exists(student_search_results_path):
            stsr_file_path = student_search_results_path
        else:
            raise FileNotFoundError(
                f"File {student_search_results_path} Not found."
            )

        if os.path.exists(dataset_path):
            dst_file_path = dataset_path
        else:
            raise FileNotFoundError(
                f"File {dataset_path} Not found."
            )

        # loading the student search results to the StudentSearchResults
        with open(stsr_file_path, 'r') as f:
            stsr_data = json.load(f)

        search_results: list[MinimalSearchResults] = []
        for i in stsr_data['search_results']:
            qu_id = i['question_id']
            question = i['question']
            retrieved_resources = i['retrieved_sources']
            student_minimal_sources: list[MinimalSource] = []
            for j in retrieved_resources:
                file_path = j['file_path']
                f_character_index = j['first_character_index']
                l_character_index = j['last_character_index']
                m_source = MinimalSource(
                    file_path=file_path,
                    first_character_index=f_character_index,
                    last_character_index=l_character_index
                )
                student_minimal_sources.append(m_source)

            minimal_search_results: MinimalSearchResults = (
                MinimalSearchResults(
                    question_id=qu_id,
                    question=question,
                    retrieved_sources=student_minimal_sources
                )
            )
            search_results.append(minimal_search_results)

        student_search_result: StudentSearchResults = StudentSearchResults(
            search_results=search_results,
            k=stsr_data['k']
        )

        # loading the dataset
        with open(dst_file_path, 'r') as f:
            dataset_data = json.load(f)

        rag_questions: list[AnsweredQuestion] = []
        for i in dataset_data['rag_questions']:
            qu_id = i['question_id']
            question = i['question']
            answer = i['answer']
            sources = i['sources']
            rag_minimal_sources: list[MinimalSource] = []
            for j in sources:
                file_path = j['file_path']
                f_character_index = j['first_character_index']
                l_character_index = j['last_character_index']
                m_source = MinimalSource(
                    file_path=file_path,
                    first_character_index=f_character_index,
                    last_character_index=l_character_index
                )
                rag_minimal_sources.append(m_source)
            answered_question = AnsweredQuestion(
                question_id=qu_id,
                question=question,
                sources=rag_minimal_sources,
                answer=answer
            )
            rag_questions.append(answered_question)

        rag_dataset = RagDataset(
            rag_questions=cast(
                list[AnsweredQuestion | UnansweredQuestion],
                rag_questions
            )
        )

        top_k_values: list[int] = [1, 3, 5, 10]
        recalls: list[float] = [
            rag_metrics_recall(
                rag_dataset,
                student_search_result,
                top_k_values[0]
            ),
            rag_metrics_recall(
                rag_dataset,
                student_search_result,
                top_k_values[1]
            ),
            rag_metrics_recall(
                rag_dataset,
                student_search_result,
                top_k_values[2]
            ),
            rag_metrics_recall(
                rag_dataset,
                student_search_result,
                top_k_values[3]
            ),
        ]

        recalls_hashmap: dict[str, float] = {}
        for i, top_k in enumerate(top_k_values):
            recalls_hashmap[str(top_k)] = recalls[i]

        for k, v in recalls_hashmap.items():
            print(f"Recall@{k}: {v:.2f}%")


def main() -> None:
    try:
        fire.Fire(Main)
    except (
        ValueError,
        FileNotFoundError,
        FileExistsError,
        NotImplementedError,
        NotADirectoryError,
        JSONDecodeError
    ) as e:
        print(f"ERORR -> {e}")


if __name__ == "__main__":
    main()
