from pydantic import BaseModel, Field
from src.DataModels.minimal_source import MinimalSource
import uuid
from typing import List


class UnansweredQuestion(BaseModel):
    """represents the unanswered questions."""
    question_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    question: str


class AnsweredQuestion(UnansweredQuestion):
    """represents the answered question"""
    sources: List[MinimalSource]
    answer: str
