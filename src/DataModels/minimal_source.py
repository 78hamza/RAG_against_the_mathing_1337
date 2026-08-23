from pydantic import BaseModel


class MinimalSource(BaseModel):
    """represents a single source of information"""
    file_path: str
    first_character_index: int
    last_character_index: int

