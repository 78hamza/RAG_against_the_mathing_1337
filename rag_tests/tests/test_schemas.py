import pytest
from pydantic import ValidationError

from src.schemas.answered_and_unanswered import AnsweredQuestion
from src.schemas.minimal_search_result_and_minimal_answer import (
    MinimalAnswer, MinimalSearchResults,
)
from src.schemas.minimal_source import MinimalSource
from src.schemas.rag_dataset import RagDataset
from src.schemas.student_search_result import StudentSearchResults
from src.schemas.student_search_result_and_answer import (
    StudentSearchResultsAndAnswer,
)


def ms(**kw):
    base = dict(file_path="a.md", first_character_index=0,
                last_character_index=10)
    base.update(kw)
    return MinimalSource(**base)


def test_minimal_source_roundtrip():
    s = ms()
    assert MinimalSource(**s.model_dump()) == s


@pytest.mark.parametrize("missing", ["file_path", "first_character_index",
                                     "last_character_index"])
def test_minimal_source_requires_fields(missing):
    data = dict(file_path="a", first_character_index=0, last_character_index=1)
    data.pop(missing)
    with pytest.raises(ValidationError):
        MinimalSource(**data)


def test_minimal_source_rejects_non_int_index():
    with pytest.raises(ValidationError):
        ms(first_character_index="abc")


def test_search_results_requires_k():
    with pytest.raises(ValidationError):
        StudentSearchResults(search_results=[])


def test_student_search_results_json_roundtrip():
    r = StudentSearchResults(
        search_results=[MinimalSearchResults(
            question_id="1", question="q", retrieved_sources=[ms()])],
        k=3)
    again = StudentSearchResults.model_validate_json(r.model_dump_json())
    assert again == r


def test_answer_extends_search_results():
    a = MinimalAnswer(question_id="1", question="q",
                      retrieved_sources=[ms()], answer="text")
    assert a.answer == "text"
    with pytest.raises(ValidationError):
        MinimalAnswer(question_id="1", question="q", retrieved_sources=[ms()])


def test_results_and_answers_container():
    c = StudentSearchResultsAndAnswer(search_results=[
        MinimalAnswer(question_id="1", question="q",
                      retrieved_sources=[], answer="x")], k=5)
    assert c.k == 5 and c.search_results[0].answer == "x"


def test_rag_dataset_holds_answered_questions():
    d = RagDataset(rag_questions=[AnsweredQuestion(
        question_id="1", question="q", sources=[ms()], answer="a")])
    assert d.rag_questions[0].sources[0].file_path == "a.md"


def test_answered_question_requires_sources():
    with pytest.raises(ValidationError):
        AnsweredQuestion(question_id="1", question="q", answer="a")
