*This project has been created as part of the 42 curriculum by hbouzian*

# Description

rag_against_the_machine is a Retrieval-Augmented Generation system built from scratch over the vLLM 0.10.1 repository. Given a question about vLLM, it retrieves the most relevant pieces of the repository (documentation and Python source), then asks a small local model, Qwen/Qwen3-0.6B, to answer using only those pieces.

The pipeline has four stages: index (chunk, tokenize, build an inverted index), retrieve (BM25), augment (build the prompt), generate (Qwen3-0.6B). The mandatory part is purely lexical and hand-written. As a bonus there is semantic retrieval with sentence embeddings, hybrid retrieval with Reciprocal Rank Fusion, and a small local HTTP API with a simple web page.

The vLLM repository is only the corpus. It is read as text and never imported or run.

# Instructions

Requirements: Python 3.10+, uv. The corpus must be placed in `data/raw/vllm-0.10.1/` and the datasets in `data/datasets/UnansweredQuestions/` and `data/datasets/AnsweredQuestions/`.

```bash
uv sync
uv run python -m src index --max_chunk_size 2000
```

`data/processed/` is created by the `index` command. `data/raw/` and `data/datasets/` are inputs and must already exist. Neither `data/raw/` nor `data/processed/` is committed to git.

Files created by the commands:
- `data/processed/chunk_meta.json`, `chunk_stats.json`, `postings_list.json`, `other_meta_data.json` (lexical index)
- `data/processed/embedded_index.json` (only when indexing with `--embedded`)
- `<save_directory>/student_search_result.json` (from `search_dataset`)
- `<save_directory>/student_search_answer_result.json` (from `answer_dataset`)

The Makefile wraps the common commands, with overridable variables (`MAX_CHUNK_SIZE`, `TOP_K`, `DATASET_PATH`, `SAVE_DIRECTORY`, `SAVE_DIRECTORY_ANSWER`, `HYBRID`).

## Running the moulinette on macOS

The moulinette is shipped as Linux binaries, which do not run on macOS. Docker is used as a disposable Linux shell.

```bash
docker run --rm -it -v /path/to/rag_against_the_machine:/workspace -w /workspace ubuntu bash
```

- `--rm` deletes the container when you exit.
- `-it` gives an interactive terminal.
- `-v host:container` mounts the project so files are shared both ways.
- `-w /workspace` starts the shell inside the project.

On Docker Desktop for Mac the project path must be listed under Settings, Resources, File Sharing. Then, inside the container:

```bash
chmod +x moulinette-ubuntu
mv moulinette-ubuntu moulinette
./moulinette evaluate_student_search_results \
  data/output/search_results/UnansweredQuestions/student_search_result.json \
  data/datasets/AnsweredQuestions/dataset_docs_public.json --k 10
```

# Usage examples

```bash
# 1. build the index (once)
uv run python -m src index --max_chunk_size 2000

# 2. search one query
uv run python -m src search "How to configure the OpenAI server?" --k 10

# 3. search a whole dataset
uv run python -m src search_dataset \
  --dataset_path data/datasets/UnansweredQuestions/dataset_docs_public.json \
  --k 10 \
  --save_directory data/output/search_results/UnansweredQuestions

# 4. score with the moulinette (see Instructions), or with our own evaluate
uv run python -m src evaluate \
  --student_search_results_path data/output/search_results/UnansweredQuestions/student_search_result.json \
  --dataset_path data/datasets/AnsweredQuestions/dataset_docs_public.json

# 5. answer one question
uv run python -m src answer "How to configure the OpenAI server?" --k 5

# 6. answer a whole dataset
uv run python -m src answer_dataset \
  --student_search_results_path data/output/search_results/UnansweredQuestions/student_search_result.json \
  --save_directory data/output/search_results_and_answer/UnansweredQuestions
```

Bonus options, all off by default so the mandatory behaviour is unchanged:

```bash
uv run python -m src index --max_chunk_size 2000 --embedded
uv run python -m src search "..." --k 10 --semantic
uv run python -m src search "..." --k 10 --hybrid
```

Each run of `search_dataset` and `answer_dataset` is scoped by dataset in `--save_directory`, because the public datasets share file names and would otherwise overwrite each other. Every path is a CLI argument, nothing is hard-coded.

# System architecture

Two flows, separated by files on disk.

Offline (index, runs once):
walk corpus, chunk each file, tokenize each chunk, build inverted index and statistics, write them to `data/processed/`. With `--embedded`, each chunk is also embedded and the vectors are written alongside.

Online (search, answer, runs per query):
load the index from disk, tokenize the query with the same tokenizer, score candidate chunks, return the top-k sources, then optionally build a prompt from those chunks and generate an answer.

Each CLI command is a separate process. Nothing survives in memory between commands, so the index files and the search result files are the hand-off between stages. Models and index files are loaded lazily and once per process, so `index`, `search` and `evaluate` never load the language model.

File system design:
- `data/raw/`: the indexed sources (input, never written).
- `data/processed/`: everything `index` produces.
- `data/datasets/`: question datasets (input).
- `data/output/search_results/<DatasetScope>/` and `data/output/search_results_and_answer/<DatasetScope>/`: outputs of the dataset commands.

Code layout under `src/`: chunkers, tokenizer, indexer, retrievers (BM25, semantic, hybrid), augmentation, generation, pydantic schemas, evaluation, and the CLI entry point (`__main__`, built with Fire). The HTTP API is a second entry point that calls the same underlying search and answer logic.

# Chunking strategy

A chunk is a contiguous slice of one file. Its character offsets in the raw file are the answer the system reports, so every chunker works on positions, never on split strings. Offsets are always computed against the raw text exactly as read, and every chunker tiles the file with no gaps and no overlap. No chunk exceeds `max_chunk_size` (2000 by default).

Markdown (documentation): header-aware splitting.
- The file is scanned line by line with a running position counter.
- A line starting with `#` or `##` followed by a space opens a new section.
- Fenced code blocks are tracked, so a `# comment` inside a code block is never taken as a header.
- A section longer than the maximum goes to a recursive splitter.

Python (source code): structure-aware splitting.
- Every `def`, `async def` and `class` line starts a chunk, including methods, so each method is its own chunk.
- Decorators are attached to the definition below them: the chunk starts at the first decorator.
- Everything before the first definition (license header, imports, constants) forms one chunk.
- A definition longer than the maximum goes to the recursive splitter.

Recursive splitter (shared): tries the separators `"\n\n"`, then `"\n"`, then `" "`. At each level it finds cut positions inside the span and packs them greedily, cutting at the last position that still fits. A piece that is still too big is split again with the next separator. When no separator is left, it falls back to fixed-size cuts, which always terminate. The separator goes to the end of the previous chunk, so spans stay contiguous.

Why this choice: ground-truth spans for docs are long (mostly above 1000 characters), so section-sized chunks overlap them well. Ground-truth spans for code are short and often start inside a function (mean around 820 characters), so method-sized chunks give the best chance of overlap, and the 2000 cap keeps the IoU bar reachable.

# Retrieval method

Tokenization (same function at index time and query time): text is lowercased, then two token forms are extracted. Whole tokens keep underscores (`max_num_seqs`). Tokens containing an underscore are also split into their parts (`max`, `num`, `seqs`). Plain words are not duplicated. This is because code questions often quote identifiers verbatim, while others paraphrase them.

Index: an inverted index `term -> {chunk_id: term frequency}`, plus per-chunk length, chunk count N and average chunk length. A chunk id is `file_path::start_end`, which is unique across the corpus. Only `.py` files under `vllm/` and `.md` files in the repository root and under `docs/` are indexed.

Scoring: BM25 (ATIRE style, see Trotman et al., "Improvements to BM25 and Language Models Examined") with k1 = 1.2 and b = 0.75 and a smoothed IDF so that common terms never get a negative weight. Only chunks sharing at least one term with the query are scored, which comes directly from the postings lists.

Semantic retrieval (bonus): chunks are embedded with a sentence-transformers model, the query is embedded the same way, and chunks are ranked by cosine similarity (brute force, which is fast enough at this corpus size).

Hybrid retrieval (bonus): the lexical and semantic ranked lists are merged with Reciprocal Rank Fusion, `score = sum of 1 / (60 + rank)` over the lists where the chunk appears. RRF uses ranks instead of scores, which avoids comparing BM25 scores with cosine similarities.

Augmentation and generation: the retrieved chunk texts are re-read from the raw files by offsets, assembled with an instruction and the question into one chat message, and passed to Qwen3-0.6B through the chat template. The length of the prompt is checked against the model's context window.

# Performance analysis

Measured with the provided moulinette, k = 10. Embedding model for the semantic and hybrid rows: BAAI/bge-large-en-v1.5.

Docs (target: recall@5 of at least 80%)

| Method | @1 | @3 | @5 | @10 |
|---|---|---|---|---|
| Lexical (BM25) | 62.0 | 77.0 | 82.0 | 88.0 |
| Semantic | 38.0 | 55.0 | 60.0 | 65.0 |
| Hybrid (RRF) | 58.0 | 71.0 | 80.0 | 85.0 |

Code (target: recall@5 of at least 50%)

| Method | @1 | @3 | @5 | @10 |
|---|---|---|---|---|
| Lexical (BM25) | 36.4 | 58.6 | 63.6 | 70.7 |
| Semantic | 21.2 | 32.3 | 36.4 | 46.5 |
| Hybrid (RRF) | 25.3 | 55.6 | 63.6 | 73.7 |

Reading the results:
- The mandatory lexical system clears both thresholds at recall@5 (82% on docs, 63.6% on code).
- Semantic search alone is clearly weaker, especially on code, where questions quote identifiers that embeddings blur.
- Hybrid recovers most of that gap but does not beat lexical at recall@5. It is slightly lower on docs (80.0 against 82.0), equal on code at @5, and better only on code at @10 (73.7 against 70.7). For this reason lexical stays the default and hybrid is an option.
- Code is harder than docs because its target spans are short and scattered, and a correct chunk is often present but not ranked first (code recall goes from 36.4% at @1 to 70.7% at @10).

Two bugs found through measurement:
- Flat recall: recall@1, @3, @5 and @10 were all identical (58% docs, 38.4% code). The cause was in the dataset command, which wrote only one source per question. After the fix, docs went to 59 / 77 / 82 / 85 and code to 38.4 / 53.5 / 59.6 / 68.7.
- Negative IDF: the first scorer used `log(N / df)`, which is negative for terms present in more than half of the chunks. It was replaced by the smoothed form.

Timings: index time: TODO, search_dataset time on 100 questions: TODO. The subject limits are 5 minutes for indexing and 90 seconds for 200 questions.

Generation runs on CPU only. With `max_new_tokens` at 500 it took roughly 160 to 220 seconds per question, which is why answer generation is slow to iterate on. The subject sets no time limit on it.

# Design decisions

- One flat index of all chunks (docs and code together), because a query does not say in advance which kind of file holds the answer.
- Chunk offsets are the answer, so every chunker is written in terms of positions and tiles the file exactly.
- Tokenizer emits whole and split forms for identifiers only, which keeps the index smaller than duplicating every word.
- Corpus scope: only `vllm/**/*.py`, `docs/**/*.md` and root `*.md`. The ground-truth sources only live there, and indexing tests, kernels and build files would add noise and distort IDF.
- Indexing and search are separate processes. Search never re-chunks, it only loads the persisted index.
- Index stored as JSON first, because it can be inspected by eye while debugging. Loading time stays within budget at this size.
- Lexical retrieval is the default. Semantic and hybrid are optional flags that default to off, so a plain run always gives the mandatory behaviour.
- Fusion by ranks (RRF) rather than score normalization.
- Each model (language model, embedding model, tokenizer) and the index data are loaded lazily and once per process.

# Challenges faced

- The moulinette ships as Linux binaries and development was done on macOS. Solved with Docker, after allowing the project path in Docker Desktop file sharing.
- On an Intel Mac the latest PyTorch has no wheel, so the generation model could not be loaded locally without pinning older versions.
- Keeping character offsets exact. Any strip, normalization or counting mistake silently shifts every span and recall drops with no error. The fix was to measure positions only on the raw string and to check that chunks tile the file.
- Recursive splitting: empty spans and duplicates appeared when no separator existed inside a long unbroken line (for example a base64 blob), and the `sp[1] - sp[1]` typo made oversized chunks pass the size check. Fixed and tested on purpose-built text.
- Python chunking: decorators were being attached to the previous method, and docstrings or comments inside code could look like boundaries.
- Hybrid retrieval did not beat lexical, so the honest conclusion is that it is an option and not the default.
- Slow CPU generation limited how often answers could be re-run.

# Technical choices

- Python with uv for dependency management (`pyproject.toml` and `uv.lock` at the root).
- pydantic for all data models and validation of the JSON files.
- Fire for the CLI, tqdm for progress bars.
- transformers with `Qwen/Qwen3-0.6B` (AutoModelForCausalLM, chat template) for generation.
- sentence-transformers and numpy for embeddings and cosine similarity (bonus).
- FastAPI and uvicorn for the HTTP API (bonus).
- The lexical pipeline (chunking, tokenizing, inverted index, BM25, evaluation) uses no retrieval library, on purpose, to understand every step.
- Docker only to run the Linux moulinette on macOS.

# Feature list

Mandatory:
- `index`, `search`, `search_dataset`, `answer`, `answer_dataset`, `evaluate`
- Two chunking strategies (Markdown and Python) with a 2000 character cap
- Inverted index with BM25 ranking
- Own recall@k that matches the moulinette
- Pydantic models for all inputs and outputs
- Makefile and clean error messages for missing files, bad arguments and empty queries

Bonus:
- Semantic retrieval with sentence embeddings (`--embedded`, `--semantic`)
- Hybrid retrieval with Reciprocal Rank Fusion (`--hybrid`)
- Local HTTP API (`/search` and `/answer`), with a small static web page served by FastAPI

Not implemented: incremental indexing, caching.

HTTP API usage:

```bash
uv run uvicorn src.api.main:app
curl "http://127.0.0.1:8000/search?query=how+does+lora+work&k=5&semantic=false&hybrid=false"
```

Interactive docs are at `/docs` and the web page at `/`.

# Resources

- RAG evaluation guide: https://www.evidentlyai.com/llm-guide/rag-evaluation
- Chunking strategies: https://community.databricks.com/t5/technical-blog/the-ultimate-guide-to-chunking-strategies-for-rag-applications/ba-p/113089
- Evaluating chunking (Chroma research): https://www.trychroma.com/research/evaluating-chunking
- Recursive character text splitting: https://paths.grasp.study/modules/3e587463-4aa0-4834-88bf-82d058bb7318/lessons/d5e66689-9644-4880-b507-9a93c630bf87
- Inverted index explained (video): https://youtu.be/iHHqnyThrqE
- Trotman et al., Improvements to BM25 and Language Models Examined: https://andrewtrotman.github.io/papers/2014-2.pdf
- Manning, Raghavan, Schutze, Introduction to Information Retrieval: https://nlp.stanford.edu/IR-book/
- Reimers and Gurevych, Sentence-BERT (2019): https://arxiv.org/abs/1908.10084
- vLLM documentation: https://docs.vllm.ai/en/latest/
- Transformers documentation: https://huggingface.co/docs/transformers/en/index
- FastAPI documentation: https://fastapi.tiangolo.com/deployment/manually/
- tqdm: https://github.com/tqdm/tqdm
- Python Fire: https://github.com/google/python-fire
- Hybrid search example: https://www.kaggle.com/code/paulojunqueira/rag-hybrid-search-in-boardgame-rulebooks-pdf
- Query optimization example: https://www.kaggle.com/code/gabrielvinicius/advanced-rag-query-optimization

AI usage: Claude was used as a tutor to explain concepts (BM25, tokenization, recursive splitting, RRF, FastAPI), to review code and to debug. The chunkers, tokenizer, indexer, retrievers, fusion, CLI and evaluation were written by me. The static web page and Makefile snippets were produced with its help.

docker builder prune -a --force