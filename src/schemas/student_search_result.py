from pydantic import BaseModel
from src.DataModels.minimal_search_result_and_minimal_answer import (
    MinimalSearchResults
)
from typing import List


class StudentSearchResults(BaseModel):
    """represents search results."""
    search_results: List[MinimalSearchResults]
    k: int

