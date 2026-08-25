from indexing import Index
import argparse
import os
import sys


def get_args():
    arg_parse = argparse.ArgumentParser()

    arg_parse.add_argument("--corpus",
            default="/Users/hbouzian/goinfre/rag/learning/indexing/corpus")

    arg_parse.add_argument("--terms",
            default="/Users/hbouzian/goinfre/rag/learning/indexing/terms.txt")

    arg_parse.add_argument("--scorer",
            default="tf-idf")


    return arg_parse.parse_args()


def get_corpus_data(dir_path: str) -> dict[str, str]:
    res: dict[str, str] = {}

    for filename in os.listdir(dir_path):
        file_path = os.path.join(dir_path, filename)
        if os.path.isfile(file_path):
            with open(file_path, 'r') as f:
                data = f.read()
                res[file_path] = data

    return res


def get_terms(terms_file: str) -> list[str]:
    res: list[str] = []

    with open(terms_file, 'r') as f:
        data = f.read()

    res = data.split('\n')
    return res


def main():
    print("------- Scoring with tf-idf -------------\n")

    args = get_args()

    dir_path = args.corpus
    term_path = args.terms
    scorer = args.scorer

    corpus = get_corpus_data(dir_path)
    terms = get_terms(term_path)

    scores: dict[str, float] = {}

# let's loop now for each term
    for term in terms:
        print(f"Term: {term}")
        for doc in corpus.keys():
            index = Index(corpus[doc], corpus, term)
            if scorer == "tf-idf":
                score = index.tf_idf()
            elif scorer == "bm25":
                score = index.tf_idf()
            else:
                print("Please select a valid scorere between these two: tf-idf, bm25")
                sys.exit(1)
            scores[term] = score
            doc_name = doc.split('/')[-1]
            print(f"- score: {score} for doc: {doc_name}")
        print()

    print(f"These results from the <{scorer}> scorer.")


if __name__ == "__main__":
    main()

