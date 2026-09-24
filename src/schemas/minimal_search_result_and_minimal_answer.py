from pydantic import BaseModel
from src.DataModels.minimal_source import MinimalSource
from typing import List


class MinimalSearchResults(BaseModel):
    """represents the search results and answers."""
    question_id: str
    question: str
    retrieved_sources: List[MinimalSource]


class MinimalAnswer(MinimalSearchResults):
    """represents teh search results and answers."""
    answer: str
