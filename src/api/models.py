from pydantic import BaseModel


from src.schemas.minimal_source import MinimalSource


class SearchResponse(BaseModel):
    """represents search response for the http api calls"""
    query: str
    retrieved_snippets: list[MinimalSource]


class AnswerResponse(BaseModel):
    """represents answer response for the http api calls"""
    query: str
    answer: str
