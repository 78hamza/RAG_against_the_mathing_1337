PYTHON := python3
SRC := src

MODEL ?= "Qwen/Qwen3-0.6B"
EMBEDDING_MODEL ?= "sentence-transformers/all-MiniLM-L6-v2"

MAX_CHUNK_SIZE ?= 2000
EMBEDDED       ?= false
SEMANTIC       ?= false
HYBRID         ?= false

K     ?= 10
QUERY ?= "what is vllm, in the LLM applications"

DATASET_PATH          ?= "data/datasets/UnansweredQuestions/dataset_docs_public.json"
SAVE_DIRECTORY        ?= "data/output/search_results/UnansweredQuestions"
STUDENT_SEARCH_RESULT ?= "data/output/search_results/UnansweredQuestions/student_search_result.json"
SAVE_DIRECTORY_ANSWER ?= "data/output/search_results_and_answer/UnansweredQuestions"

MYPY_FLAGS := \
	--warn-return-any \
	--warn-unused-ignores \
	--ignore-missing-imports \
	--disallow-untyped-defs \
	--check-untyped-defs

.PHONY: install run debug clean lint lint-strict \
	index search search_dataset answer answer_dataset evaluate

install:
	uv sync

run:
	uv run $(PYTHON) -m $(SRC)

index:
	uv run $(PYTHON) -m $(SRC) \
		--model_name=$(MODEL) \
		--embedding_model_name=$(EMBEDDING_MODEL) \
		index \
		--max_chunk_size=$(MAX_CHUNK_SIZE) \
		$(if $(filter true,$(EMBEDDED)),--embedded)

search:
	uv run $(PYTHON) -m $(SRC) \
		--model_name=$(MODEL) \
		--embedding_model_name=$(EMBEDDING_MODEL) \
		search \
		--query=$(QUERY) \
		--k=$(K) \
		$(if $(filter true,$(SEMANTIC)),--semantic) \
		$(if $(filter true,$(HYBRID)),--hybrid)

search_dataset:
	uv run $(PYTHON) -m $(SRC) \
		--model_name=$(MODEL) \
		--embedding_model_name=$(EMBEDDING_MODEL) \
		search_dataset \
		--dataset_path=$(DATASET_PATH) \
		--k=$(K) \
		--save_directory=$(SAVE_DIRECTORY) \
		$(if $(filter true,$(SEMANTIC)),--semantic) \
		$(if $(filter true,$(HYBRID)),--hybrid)

answer:
	uv run $(PYTHON) -m $(SRC) \
		--model_name=$(MODEL) \
		--embedding_model_name=$(EMBEDDING_MODEL) \
		answer \
		--query=$(QUERY) \
		--k=$(K) \
		$(if $(filter true,$(SEMANTIC)),--semantic) \
		$(if $(filter true,$(HYBRID)),--hybrid)

answer_dataset:
	uv run $(PYTHON) -m $(SRC) \
		--model_name=$(MODEL) \
		--embedding_model_name=$(EMBEDDING_MODEL) \
		answer_dataset \
		--student_search_results_path=$(STUDENT_SEARCH_RESULT) \
		--save_directory=$(SAVE_DIRECTORY_ANSWER)

evaluate:
	uv run $(PYTHON) -m $(SRC) --model_name=$(MODEL) --embedding_model_name=$(EMBEDDING_MODEL) \
		evaluate \
		--student_search_results_path=$(STUDENT_SEARCH_RESULT) \
		--dataset_path=$(DATASET_PATH)


debug:
	uv run $(PYTHON) -m pdb -m $(SRC) --model_name=$(MODEL) --embedding_model_name=$(EMBEDDING_MODEL)

api:
	uv run uvicorn src.api.app:app --port=8082

clean:
	rm -rf __pycache__ .mypy_cache .pytest_cache
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete

lint:
	uv run flake8 $(SRC)
	uv run mypy $(SRC) $(MYPY_FLAGS)

lint-strict:
	uv run flake8 $(SRC)
	uv run mypy $(SRC) --strict
