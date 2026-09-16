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

