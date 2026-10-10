from typing import Any
from pathlib import Path


from fastapi import FastAPI, HTTPException, status
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse


from json import JSONDecodeError


from src.__main__ import Main
from src.api.models import SearchResponse
from src.api.models import AnswerResponse
from src.schemas.minimal_source import MinimalSource


MAIN: Main = Main()
BASE_DIR: Path = Path(__file__).resolve().parent
STATIC_PATH: Path = BASE_DIR / "static"

app = FastAPI()

app.mount(
    '/static',
    StaticFiles(directory=str(STATIC_PATH)),
    name="static"
)


@app.get('/')
async def serve_index() -> FileResponse:
    return FileResponse(STATIC_PATH / "index.html")


@app.get('/search')
def search_request(
    query: str,
    k: int,
    semantic: bool = False,
    hybrid: bool = False
) -> SearchResponse:
    try:
        retrieved_snippets: list[dict[str, float]] = MAIN.search(
            query,
            k,
            semantic,
            hybrid
        )

        chunk_meta: dict[str, dict[str, Any]] = MAIN.load_chunk_meta

        minimal_sources: list[MinimalSource] = []
        for i in retrieved_snippets:
            ch_id, _ = list(i.items())[0]
            file_path: str = chunk_meta['chunks'][ch_id]['file_path']
            start: int = chunk_meta['chunks'][ch_id]['start']
            end: int = chunk_meta['chunks'][ch_id]['end']

            minimal_sources.append(
                MinimalSource(
                    file_path=file_path,
                    first_character_index=start,
                    last_character_index=end
                )
            )

        return SearchResponse(
            query=query,
            retrieved_snippets=minimal_sources
        )
    except (
        ValueError,
        FileNotFoundError,
        FileExistsError,
        NotImplementedError,
        NotADirectoryError,
        JSONDecodeError
    ) as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Error: {str(e)}"
        )


@app.get('/answer')
def answer_request(
    query: str,
    k: int,
    semantic: bool = False,
    hybrid: bool = False
) -> AnswerResponse:
    try:
        answer: str = MAIN.answer(query, k, semantic, hybrid)
        return AnswerResponse(
            query=query,
            answer=answer
        )
    except (
        ValueError,
        FileNotFoundError,
        FileExistsError,
        NotImplementedError,
        NotADirectoryError,
        JSONDecodeError
    ) as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Error: {str(e)}"
        )
