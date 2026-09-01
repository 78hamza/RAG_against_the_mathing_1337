"""
So now here where i will understands the python docs how they chunked and sized for each chunks

so i need to answer these questions:
    - are spans function-size, class-sized, or smaller
    - do they start at def, class or in the middle of them
    - do they include the docstring, decorators and comments
    - how wide exactly (by number)
    - what the question look like.


so to answwer these question we gonna to exctract from the public file these:
    - spans
    - file_paths
    - the question; i need this one to get look how the question look like.
"""


import json
from typing import Any
import sys


def get_raw_data(raw_file_path: str) -> str:
    """Gets the raw data"""
    with open(raw_file_path, 'r') as f:
        data = f.read()
    return data


def load_public_file(pb_file_path: str) -> list[[dict[Any, Any]]]:
    """Loads the public code questions answer."""
    with open(pb_file_path, 'r') as f:
        data: dict[Any, Any] = json.load(f)

    return data['rag_questions']


def extract_spans(public_json: list[dict[str, Any]]) -> list[tuple[int, int]]:
    """Extract the spans from the public json data."""
    spans: list[tuple[int, int]] = []
    
    for i in public_json:
        spans.append((i['sources'][0].get('first_character_index'),
            i['sources'][0].get('last_character_index')))

    return spans


def extract_questions(public_json: list[dict[str, Any]]) -> list[str]:
    """Extract the questions from the public json data."""
    questions: list[str] = []

    for i in public_json:
        questions.append(i.get('question'))

    return questions


def get_sources(public_json: list[dict[str, Any]]):
    sources: list[list[dict[str, str | int]]] = []
    
    for i in public_json:
        sources.append(i.get('sources'))

    return sources


def spans_sized(sources: list[list[dict[str, str | int]]]) -> dict[tuple[int, int], str]:
    """Checks the spans size, from `def` functions or classes or others
    I build a dict and for each span i will mapped by the first
    word start with. we need this for analysis.
    """
    res: dict[tuple[int, int], str] = {}

    for source in sources:
        text = get_raw_data(source[0].get('file_path'))
        start, end = source[0].get('first_character_index'), source[0].get('last_character_index')

        chunk = text[start:end]
        res[(start, end)] = chunk
    return res


def spans_sized_analysis(spans_sized: dict[str, Any]) -> Any:
    """Analyse the span sized results"""
    pass


def question_analysis(questions: list[str]) -> Any:
    """For here i can do like look
    what is the work in the question that appears in most of the chunk we are"""
    pass


def max_spans_size(spans: list[tuple[int, int]]):
    return max(spans, key=lambda s: s[1] - s[0])


def min_spans_size(spans: list[tuple[int, int]]):
        return min(spans, key=lambda s: s[1] - s[0])


def avg_span_size(spans: list[tuple[int, int]]):
    sum_sizes = sum(s[1] - s[0] for s in spans)
    return sum_sizes/len(spans)


if __name__ == "__main__":
    pb_file_path = sys.argv[1]
    pb_data = load_public_file(pb_file_path)
    sources = get_sources(pb_data)
    spans = extract_spans(pb_data)
    # print(f"spans: {extract_spans(pb_data)}")
    # print(f"questions: {extract_questions(pb_data)}")
    chunks = spans_sized(sources)

    for i in range(10):
        span = spans[i]
        chunk = chunks.get(span)
        print(span)
        print(chunk)
        print('--------------')

    max_sp_size = max_spans_size(spans)
    min_sp_size = min_spans_size(spans)
    avg_sp_size = avg_span_size(spans)
    print(f"max span size: {max_sp_size} -> {max_sp_size[1] - max_sp_size[0]}")
    print(f"min span size: {min_sp_size} -> {min_sp_size[1] - min_sp_size[0]}")
    print(f"max span size: {avg_sp_size}")