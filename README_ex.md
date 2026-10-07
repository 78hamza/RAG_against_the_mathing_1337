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



## evaluations

-> semantic:

*docs*
```bash
➜  rag git:(evaluations) ✗ ./moulinette-fedora evaluate_student_search_results data/output/search_results/UnansweredQuestions/student_search_result.json data/datasets/AnsweredQuestions/dataset_docs_public.json --k=10
Student data is valid: True
Total number of questions: 100
Total number of questions with sources: 100
Total number of questions with student sources: 100

🎯 Evaluation Results
========================================
📊 Questions evaluated: 100
📈 Recall@1: 0.380 (38.0%)
📈 Recall@3: 0.550 (55.0%)
📈 Recall@5: 0.600 (60.0%)
📈 Recall@10: 0.650 (65.0%)
{'recall@1': 0.38, 'recall@3': 0.55, 'recall@5': 0.6, 'recall@10': 0.65}
```

-> hybrid:

*code*

### code:

*semantic*

```bash
➜  rag git:(evaluations) ✗ ./moulinette-fedora evaluate_student_search_results data/output/search_results/UnansweredQuestions/student_search_result.json data/datasets/AnsweredQuestions/dataset_code_public.json --k=10
Student data is valid: True
Total number of questions: 99
Total number of questions with sources: 99
Total number of questions with student sources: 99

🎯 Evaluation Results
========================================
📊 Questions evaluated: 99
📈 Recall@1: 0.212 (21.2%)
📈 Recall@3: 0.323 (32.3%)
📈 Recall@5: 0.364 (36.4%)
📈 Recall@10: 0.465 (46.5%)
{'recall@1': 0.21212121212121213, 'recall@3': 0.32323232323232326, 'recall@5': 0.36363636363636365, 'recall@10': 0.46464646464646464}
```

*hybrid*

```bash
➜  rag git:(evaluations) ✗ ./moulinette-fedora evaluate_student_search_results data/output/search_results/UnansweredQuestions/student_search_result.json data/datasets/AnsweredQuestions/dataset_code_public.json --k=10
Student data is valid: True
Total number of questions: 99
Total number of questions with sources: 99
Total number of questions with student sources: 99

🎯 Evaluation Results
========================================
📊 Questions evaluated: 99
📈 Recall@1: 0.253 (25.3%)
📈 Recall@3: 0.556 (55.6%)
📈 Recall@5: 0.636 (63.6%)
📈 Recall@10: 0.737 (73.7%)
{'recall@1': 0.25252525252525254, 'recall@3': 0.5555555555555556, 'recall@5': 0.6363636363636364, 'recall@10': 0.7373737373737373}
```

*standard / lexical search*

```bash
➜  rag git:(evaluations) ✗ ./moulinette-fedora evaluate_student_search_results data/output/search_results/UnansweredQuestions/student_search_result.json data/datasets/AnsweredQuestions/dataset_code_public.json --k=10
Student data is valid: True
Total number of questions: 99
Total number of questions with sources: 99
Total number of questions with student sources: 99

🎯 Evaluation Results
========================================
📊 Questions evaluated: 99
📈 Recall@1: 0.364 (36.4%)
📈 Recall@3: 0.586 (58.6%)
📈 Recall@5: 0.636 (63.6%)
📈 Recall@10: 0.707 (70.7%)
{'recall@1': 0.36363636363636365, 'recall@3': 0.5858585858585859, 'recall@5': 0.6363636363636364, 'recall@10': 0.7070707070707071}
```


### docs:

*semantic*

```bash
➜  rag git:(evaluations) ✗ ./moulinette-fedora evaluate_student_search_results data/output/search_results/UnansweredQuestions/student_search_result.json data/datasets/AnsweredQuestions/dataset_docs_public.json --k=10 
Student data is valid: True
Total number of questions: 100
Total number of questions with sources: 100
Total number of questions with student sources: 100

🎯 Evaluation Results
========================================
📊 Questions evaluated: 100
📈 Recall@1: 0.380 (38.0%)
📈 Recall@3: 0.550 (55.0%)
📈 Recall@5: 0.600 (60.0%)
📈 Recall@10: 0.650 (65.0%)
{'recall@1': 0.38, 'recall@3': 0.55, 'recall@5': 0.6, 'recall@10': 0.65}
```

*hybrid*

```bash
➜  rag git:(evaluations) ✗ ./moulinette-fedora evaluate_student_search_results data/output/search_results/UnansweredQuestions/student_search_result.json data/datasets/AnsweredQuestions/dataset_docs_public.json --k=10
Student data is valid: True
Total number of questions: 100
Total number of questions with sources: 100
Total number of questions with student sources: 100

🎯 Evaluation Results
========================================
📊 Questions evaluated: 100
📈 Recall@1: 0.580 (58.0%)
📈 Recall@3: 0.710 (71.0%)
📈 Recall@5: 0.800 (80.0%)
📈 Recall@10: 0.850 (85.0%)
{'recall@1': 0.58, 'recall@3': 0.71, 'recall@5': 0.8, 'recall@10': 0.85}
```

*standard / lexical search*

```bash
➜  rag git:(evaluations) ✗ ./moulinette-fedora evaluate_student_search_results data/output/search_results/UnansweredQuestions/student_search_result.json data/datasets/AnsweredQuestions/dataset_docs_public.json --k=10
Student data is valid: True
Total number of questions: 100
Total number of questions with sources: 100
Total number of questions with student sources: 100

🎯 Evaluation Results
========================================
📊 Questions evaluated: 100
📈 Recall@1: 0.620 (62.0%)
📈 Recall@3: 0.770 (77.0%)
📈 Recall@5: 0.820 (82.0%)
📈 Recall@10: 0.880 (88.0%)
{'recall@1': 0.62, 'recall@3': 0.77, 'recall@5': 0.82, 'recall@10': 0.88}
```

embeddeding mode = BAAI/bge-large-en-v1.5