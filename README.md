## Running the moulinette (macOS)

The moulinette ships as Linux binaries (`moulinette-ubuntu`, `moulinette-fedora`), which don't run natively on macOS. Docker is used to provide a Linux environment.

### 1. Start a container with the project mounted

### Start a Linux container with the project mounted

\```bash
docker run --rm -it -v /path/to/rag_against_the_machine:/workspace -w /workspace ubuntu bash
\```

- `--rm` — deletes the container on exit
- `-it` — interactive terminal
- `-v host:container` — mounts the project directory so files are shared both ways
- `-w /workspace` — starts the shell inside the mounted project
- `ubuntu` — base Linux image used only as a disposable shell
- `bash` — launches an interactive shell once the container starts

This mounts the project directory into the container at `/workspace` and drops into a shell there. Files are shared both ways between host and container.

### 2. Run the moulinette inside the container

\```bash
chmod +x moulinette-ubuntu
mv moulinette-ubuntu moulinette
./moulinette evaluate_student_search_results <student_results> <answered_dataset>
\```

example:
```bash
./moulinette evaluate_student_search_results \
> data/output/search_results/student_search_result.json \
> data/datasets/AnsweredQuestions/dataset_docs_public.json --k 10
```

### 3. Exit the container

\```bash
exit
\```

No image build or Dockerfile is required — the base `ubuntu` image is used as a disposable Linux shell for running the provided binary.

## ideas
- the difference between bm25 and the elasticsearch
- add to the instruction the files that must be created. 
- add a section describing and explain the file system design used in this project.

# Resources

<a href="https://www.evidentlyai.com/llm-guide/rag-evaluation">
RAG evaluation guide.
</a>

<a href="https://community.databricks.com/t5/technical-blog/the-ultimate-guide-to-chunking-strategies-for-rag-applications/ba-p/113089">
Chunking strategies
</a>

<a href="https://docs.vllm.ai/en/latest/">
vLLM - official documentation
</a>

<a href="https://towardsdev.com/vllm-a-quick-start-cf1c48aa5890">
vLLM - medium
</a>

<a href="https://www.trychroma.com/research/evaluating-chunking">
Chunking strategies
</a>

<a href="https://paths.grasp.study/modules/3e587463-4aa0-4834-88bf-82d058bb7318/lessons/d5e66689-9644-4880-b507-9a93c630bf87">
Recursive Character Text Splitting
</a>

<a href="https://youtu.be/iHHqnyThrqE">
Inverted Index explained from Youtube.
</a>

<a href="https://andrewtrotman.github.io/papers/2014-2.pdf">
Paper `Improvements to BM25 and Language Models Examined` - Understanding deeper.
</a>

https://www.kaggle.com/code/gabrielvinicius/advanced-rag-query-optimization

https://www.kaggle.com/code/paulojunqueira/rag-hybrid-search-in-boardgame-rulebooks-pdf

<a href="https://github.com/tqdm/tqdm">
tqdm library source code.
</a>

<a href="https://github.com/google/python-fire">
Python Fire library source code.
</a>

### Transformers
<a href="https://github.com/huggingface/transformers">
Transformers - github repo.
</a>

<a href="https://huggingface.co/docs/transformers/en/index">
Transformers - Documentation.
</a>

<a href="https://huggingface.co/docs/transformers/en/models">
    Transformers - Models loading.
</a>

<a href="https://fastapi.tiangolo.com/deployment/manually/">
    FaseAPI documentation.
</a>

