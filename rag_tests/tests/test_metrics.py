"""recall@k: a source is found when same file and IoU >= 0.05."""
import inspect

import pytest

from src.eval.rag_metrics import rag_metrics_recall
from src.schemas.answered_and_unanswered import AnsweredQuestion
from src.schemas.minimal_search_result_and_minimal_answer import (
    MinimalSearchResults,
)
from src.schemas.minimal_source import MinimalSource
from src.schemas.rag_dataset import RagDataset
from src.schemas.student_search_result import StudentSearchResults


def src(path, a, b):
    return MinimalSource(file_path=path, first_character_index=a,
                         last_character_index=b)


def dataset(*questions):
    return RagDataset(rag_questions=[
        AnsweredQuestion(question_id=qid, question="q", sources=srcs,
                         answer="a") for qid, srcs in questions
    ])


def results(*items, k=10):
    return StudentSearchResults(search_results=[
        MinimalSearchResults(question_id=qid, question="q",
                             retrieved_sources=srcs) for qid, srcs in items
    ], k=k)


def recall(ds, res, k):
    """Percentage in [0, 100]; adapts to an optional load_text argument."""
    params = inspect.signature(rag_metrics_recall).parameters
    if "load_text" in params:
        return rag_metrics_recall(ds, res, lambda p, s, e: "", k)
    return rag_metrics_recall(ds, res, k)


def test_exact_match_is_found():
    ds = dataset(("1", [src("f.md", 0, 100)]))
    assert recall(ds, results(("1", [src("f.md", 0, 100)])), 5) == pytest.approx(100)


def test_wrong_file_is_not_found():
    ds = dataset(("1", [src("f.md", 0, 100)]))
    assert recall(ds, results(("1", [src("g.md", 0, 100)])), 5) == 0


def test_no_overlap_is_not_found():
    ds = dataset(("1", [src("f.md", 0, 100)]))
    assert recall(ds, results(("1", [src("f.md", 200, 300)])), 5) == 0


def test_iou_just_below_threshold_is_not_found():
    # inter 5, union 195 -> 0.0256
    ds = dataset(("1", [src("f.md", 95, 195)]))
    assert recall(ds, results(("1", [src("f.md", 0, 100)])), 5) == 0


def test_iou_just_above_threshold_is_found():
    # inter 10, union 190 -> 0.0526
    ds = dataset(("1", [src("f.md", 90, 190)]))
    assert recall(ds, results(("1", [src("f.md", 0, 100)])), 5) == pytest.approx(100)


def test_iou_exactly_five_percent_counts():
    # inter 2, union 21 + 21 - 2 = 40 -> exactly 0.05, threshold is inclusive
    ds = dataset(("1", [src("f.md", 19, 40)]))
    assert recall(ds, results(("1", [src("f.md", 0, 21)])), 5) == pytest.approx(100)


def test_top_k_cuts_the_list():
    ds = dataset(("1", [src("f.md", 0, 100)]))
    hits = [src("x.md", 0, 10)] * 2 + [src("f.md", 0, 100)]
    res = results(("1", hits))
    assert recall(ds, res, 2) == 0
    assert recall(ds, res, 3) == pytest.approx(100)


def test_recall_is_monotonic_in_k():
    ds = dataset(("1", [src("f.md", 0, 100)]), ("2", [src("g.md", 0, 100)]))
    res = results(
        ("1", [src("f.md", 0, 100), src("z", 0, 1)]),
        ("2", [src("z", 0, 1), src("z", 0, 1), src("g.md", 0, 100)]),
    )
    vals = [recall(ds, res, k) for k in (1, 2, 3)]
    assert vals == sorted(vals)
    assert vals[0] == pytest.approx(50)
    assert vals[2] == pytest.approx(100)


def test_average_over_questions():
    ds = dataset(("1", [src("f.md", 0, 100)]), ("2", [src("g.md", 0, 100)]),
                 ("3", [src("h.md", 0, 100)]), ("4", [src("i.md", 0, 100)]))
    res = results(
        ("1", [src("f.md", 0, 100)]), ("2", [src("g.md", 0, 100)]),
        ("3", [src("x.md", 0, 100)]), ("4", [src("x.md", 0, 100)]),
    )
    assert recall(ds, res, 5) == pytest.approx(50)


def test_any_ground_truth_source_is_enough():
    ds = dataset(("1", [src("f.md", 0, 100), src("g.md", 0, 100)]))
    assert recall(ds, results(("1", [src("g.md", 0, 100)])), 5) == pytest.approx(100)


def test_question_without_results_counts_as_miss():
    ds = dataset(("1", [src("f.md", 0, 100)]))
    assert recall(ds, results(("1", [])), 5) == 0


def test_results_matched_by_question_id_not_position():
    ds = dataset(("1", [src("f.md", 0, 100)]), ("2", [src("g.md", 0, 100)]))
    res = results(("2", [src("g.md", 0, 100)]), ("1", [src("f.md", 0, 100)]))
    assert recall(ds, res, 5) == pytest.approx(100)
