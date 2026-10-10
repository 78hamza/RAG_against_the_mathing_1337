"""
So here i would like to have two ranked lists.
Sparse ranked list, and the Dense ranked list retrievers.
"""


def ranked_list_mapper(
    retrieved_list: list[dict[str, float]]
) -> dict[str, int]:
    res: dict[str, int] = {}
    for i, doc in enumerate(retrieved_list, 1):
        k = next(iter(doc))
        res[k] = i

    return res


def rrf(rank: int, k: int = 60) -> float:
    return (
        1 / (k + rank)
    )


def hybrid_retriever(
    sparse_list: list[dict[str, float]],
    dense_list: list[dict[str, float]],
    top_k: int
) -> list[dict[str, float]]:
    """
    The fusion between the sparse and dense retrievers ranked lists,
    by using the RRF fusion formula.

    Args:
        sparse_list: the parse (BM25 scorer) ranked list maps
            each chunk_id with its score.
        dense_list: the dense (semantic search) ranked list maps
            each chunk_id with its score.

    Returns:
        A new uniform ranked list fused by the two sparse and dense
        ranked lists.
    """
    rrf_score_res: dict[str, float] = {}

    # First i have to convert the two ranked list
    # to map each chunk_id -> its rank in that document.
    sparse_ranked_list: dict[str, int] = ranked_list_mapper(sparse_list)
    dense_ranked_list: dict[str, int] = ranked_list_mapper(dense_list)

    union_list: set[str] = set(sparse_ranked_list.keys() |
                               dense_ranked_list.keys())

    for ch_id in union_list:
        rrf_score: float = 0.0
        if ch_id in sparse_ranked_list:
            rrf_score += rrf(sparse_ranked_list[ch_id])
        if ch_id in dense_ranked_list:
            rrf_score += rrf(dense_ranked_list[ch_id])
        rrf_score_res[ch_id] = rrf_score

    # sorte the rrf scores result
    sorted_rrf_scores_res: dict[str, float] = dict(
        sorted(rrf_score_res.items(), key=lambda item: item[1],
               reverse=True
               )
    )

    # wrap the rrf result in a list of dict objects
    # we do this step for best use cases of the retriever
    rrf_scores: list[dict[str, float]] = [
        {k: round(v, 3)} for k, v in sorted_rrf_scores_res.items()
    ]

    return rrf_scores[:top_k]
