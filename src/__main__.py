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
from src.augumenter.augument import augument
from src.generator.generate import generate


from src.DataModels.minimal_source import  MinimalSource
from src.DataModels.answered_and_unanswered import (
    UnansweredQuestion,
    AnsweredQuestion
)
from src.DataModels.minimal_search_result_and_minimal_answer import (
    MinimalSearchResults
)
from src.DataModels.rag_dataset import RagDataset
from src.DataModels.student_search_result import StudentSearchResults
from src.DataModels.student_search_result_and_answer import (
    StudentSearchResultsAndAnswer
)
from src.DataModels.minimal_search_result_and_minimal_answer import (
    MinimalAnswer
)


from transformers import AutoModelForCausalLM, AutoTokenizer
import fire
import re
from tqdm import tqdm
from enum import Enum
import json
import os
from typing import Any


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


def load_chunk_meta(chunk_meta_path: str) -> Any:
    with open(chunk_meta_path, 'r') as f:
        chunk_meta = json.load(f)
    return chunk_meta


class FactoryFiles(Enum):
    CORPUS_PATH: str = "data/raw/vllm-0.10.1"
    PROCESSED_PATH: str = "data/processed"
    CHUNK_META_PATH: str = "data/processed/chunk_meta.json"
    CHUNK_STATS_PATH: str = "data/processed/chunk_stats.json"
    POSTINGS_PATH: str = "data/processed/postings_list.json"
    OTHER_META_DATA_PATH: str = "data/processed/other_meta_data.json"

    # LOADED_DATA: tuple[Any, Any, Any, Any] = load_docs(
    #     CHUNK_META_PATH,
    #     CHUNK_STATS_PATH,
    #     POSTINGS_PATH,
    #     OTHER_META_DATA_PATH
    # )

    DATASET_PATH: str = (
        "data/datasets/UnansweredQuestions"
        "/dataset_docs_public.json"
    )
    SAVE_DIRECTORY: str = "data/output/"

    SEPS: list[str] = ['\n\n', '\n', ' ']
    K1: float = 1.2
    B: float = 0.75
    
    MODEL: str = "Qwen/Qwen3-0.6B"


def load_text(file_path: str, start: int, end: int) -> str:
    with open(file_path, 'r') as f:
        data = f.read()

    return data[start:end]


def load_chunks_text(
    relevent_chunks: list[dict[str, int]],
    chunk_meta: dict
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


class MyCLI:
    def __init__(self) -> None:
        self.model = FactoryFiles.MODEL.value
        self._llm = None
        self._tokenizer = None
        self.chunk_meta = {}

    @property
    def load_chunk_meta(self) -> Any:
        if not self.chunk_meta:
            self.chunk_meta = load_chunk_meta(FactoryFiles.CHUNK_META_PATH.value)

        return self.chunk_meta
 
    @property
    def load_llm(self) -> AutoModelForCausalLM:
        if not self._llm:
            self._llm = AutoModelForCausalLM.from_pretrained(self.model)
        return self._llm

    @property
    def load_tokenizer(self) -> AutoTokenizer:
        if not self._tokenizer:
            self._tokenizer = AutoTokenizer.from_pretrained(self.model)
        return self._tokenizer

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

    def search(self, query: str, k: int) -> list[dict[str, int]]:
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
        scores = retriever.bm25_search(k)
        return scores

    def search_dataset(self, dataset_path: str,
                       k: int, save_directory: str) -> str:
        """
        We run a search operation through a dataset.
        """
        try:
            chunk_meta = self.load_chunk_meta
        except FileNotFoundError:
            raise ValueError(
                "You must index first!"
                " Run command `index max_chunk_size`"
            )

        if os.path.exists(dataset_path):
            input_path = dataset_path
        else:
            input_path = FactoryFiles.DATASET_PATH.value

        if save_directory:
            if os.path.isfile(save_directory):
                raise ValueError(
                    "save_directory must be directory not file."
                )
            if not os.path.exists(save_directory):
                os.makedirs(save_directory)
            output_path = os.path.join(save_directory,
                "student_search_result.json")
        else:
            output_path = os.path.join(
                FactoryFiles.SAVE_DIRECTORY.value,
                "UnansweredSearchResultsDocs/search_results.json"
            )
            os.mkdir(output_path)

        # loading the doc
        # the format should respect this form:
            #   "rag_questions": [
              # {
              #   "question_id": "189c8b8a-e59c-4fca-92ad-c02df42cbe40",
              #   "question": "What activation formats does the fused batched MoE layer return in vLLM?"
              # },
        with open(input_path, 'r') as f:
            questions = json.load(f)

        minimal_search_results: list[MinimalSearchResults] = []
        for question in tqdm(questions['rag_questions'],
                             desc="Search results building"):
            qu_id = question.get('question_id')
            query = question.get('question')

            snippets = self.search(query, k)

            minimal_sources: list[MinimalSource] = []
            for sn in snippets:
                x = [(s, v) for s, v in sn.items()]
                ch_id = x[0][0]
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
        return f"File created -> {output_path}"

    def answer(self, query: str, k: int) -> str:
        try:
            chunk_meta = self.load_chunk_meta
        except FileNotFoundError:
            raise ValueError(
                "You must index first!"
                " Run command `index max_chunk_size`"
            )

        relevent_chunks = self.search(query, k)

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
            messages
        )

        return answer

    def students_question_answer(
            self,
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
        output_ids = llm.generate(input_ids, max_new_tokens=1000)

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

    def answer_dataset(self, student_search_results_path: str,
                       save_directory: str) -> None:
        try:
            chunk_meta = self.load_chunk_meta
        except FileNotFoundError:
            raise ValueError(
                "You must index first!"
                " Run command `index max_chunk_size`"
            )

        llm = self.load_llm
        tokenizer = self.load_tokenizer

        if os.path.exists(student_search_results_path):
            input_path = student_search_results_path
        else:
            input_path = FactoryFiles.DATASET_PATH.value

        if save_directory:
            if os.path.isfile(save_directory):
                raise ValueError(
                    "save_directory must be directory not file."
                )
            if not os.path.exists(save_directory):
                os.makedirs(save_directory)
            output_path = os.path.join(save_directory,
                                       "student_search_result.json")
        else:
            output_path = os.path.join(
                FactoryFiles.SAVE_DIRECTORY.value,
                "UnansweredSearchResultsDocs/search_results.json"
            )
            os.mkdir(output_path)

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

            answer = self.students_question_answer(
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
            raw['answer'] = i.answer
            res['search_results'].append(raw)

        res['k'] = st_search_results_and_answer.k

        with open(output_path, 'w') as f:
            json.dump(res, f, indent=2)

        return f"File created -> {output_path}"

    def evaluate(self, student_search_results_path: str,
                 dataset_path: str) -> None:
            pass


def main():
    fire.Fire(MyCLI)


if __name__ == "__main__":
    main()
