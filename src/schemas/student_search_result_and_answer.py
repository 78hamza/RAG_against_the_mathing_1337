from pydantic import BaseModel
from src.DataModels.minimal_search_result_and_minimal_answer import MinimalAnswer
from typing import List


class StudentSearchResultsAndAnswer(BaseModel):
    """represents search results with answer."""
    search_results: List[MinimalAnswer]
    k: int

