from typing import Any
from fastapi import FastAPI


from src.__main__ import Main


from src.http.models import SearchResponse
from src.http.models import AnswerResponse
from src.schemas.minimal_source import MinimalSource


MAIN: Main = Main()

app = FastAPI()


# i have to add another function as to index

@app.get('/search')
def search_request(
	query: str,
	k: int,
	semantic: bool = False,
	hybrid: bool = False
) -> SearchResponse:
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
				first_character_index = start,
				last_character_index = end
			)
		)

	return SearchResponse(
		query=query,
		retrieved_snippets=minimal_sources
	)


@app.get('/answer')
def answer_request(
	query: str,
	k: int,
	semantic: bool = False,
	hybrid: bool = False
) -> AnswerResponse:
	answer: str = MAIN.answer(query, k, semantic, hybrid)
	return AnswerResponse(
		query=query,
		answer=answer
	)
