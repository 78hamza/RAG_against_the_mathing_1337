from src.schemas.answered_and_unanswered import (
    AnsweredQuestion,
    UnansweredQuestion
)


from typing import List
from pydantic import BaseModel


class RagDataset(BaseModel):
    """
    A wrapper for the dataset answered question and
    unanswered question.
    """
    rag_questions: List[AnsweredQuestion | UnansweredQuestion]
