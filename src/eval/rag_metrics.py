from src.schemas.answered_and_unanswered import AnsweredQuestion
from src.schemas.minimal_search_result_and_minimal_answer import (
    MinimalSearchResults
)
from src.schemas.minimal_source import MinimalSource
from src.schemas.rag_dataset import RagDataset
from src.schemas.student_search_result import StudentSearchResults


def iou_calculation(
    span1: tuple[int, int],
    span2: tuple[int, int]
) -> float:
    intersection = max(
        0,
        min(span1[1], span2[1]) -
        max(span1[0], span2[0])
    )
    union = (
        (span1[1] - span1[0]) +
        (span2[1] - span2[0])
    ) - intersection
    return intersection / union if union > 0 else 0


def rag_metrics_recall(
    rag_dataset: RagDataset,
    st_search_results: StudentSearchResults,
    top_k: int
) -> float:
    """
    RAG metrics with recall@k metric, for retrieval evaluation.

    Args:
        rag_dataset: :class::RagDataset for the ground truth resources.
        st_search_results: :class::StudentSearchResults
        the student search results resources.
        top_k: an integer of the top-k retrieved resources.

    Returns:
        Percent value.
    """
    answered_questions: list[AnsweredQuestion] = [
        q for q in rag_dataset.rag_questions
        if isinstance(q, AnsweredQuestion)
    ]
    search_results: list[MinimalSearchResults] = (
        st_search_results.search_results
    )

    hit_hashmap: dict[str, str] = {}
    for i in search_results:
        qu_id = i.question_id
        retrieved_sources = i.retrieved_sources

        # to get the ground truth sources even this method is bad
        ground_truth_sources: list[MinimalSource] = []
        for source in answered_questions:
            s_qu_id = source.question_id
            if s_qu_id == qu_id:
                ground_truth_sources.extend(source.sources)

        validated_sources: list[MinimalSource] = []
        for gt_source in ground_truth_sources:
            matched_file_paths = [
                s for s in retrieved_sources[:top_k]
                if s.file_path == gt_source.file_path
            ]
            for m_source in matched_file_paths:
                iou = iou_calculation(
                    (
                        m_source.first_character_index,
                        m_source.last_character_index
                    ),
                    (
                        gt_source.first_character_index,
                        gt_source.last_character_index
                    )
                )
                if iou <= 0.05:
                    continue
                else:
                    validated_sources.append(m_source)
        if not validated_sources:
            hit_hashmap[qu_id] = "miss"
        else:
            hit_hashmap[qu_id] = "hit"

    # recall calcualtion
    hit_questions = [
        v for _, v in hit_hashmap.items()
        if v == "hit"
    ]
    recall = len(hit_questions) / len(hit_hashmap)
    return recall * 100
