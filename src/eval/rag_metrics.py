from src.schemas.answered_and_unanswered import AnsweredQuestion
from src.schemas.minimal_search_result_and_minimal_answer import MinimalSearchResults
from src.schemas.minimal_source import MinimalSource
from src.schemas.rag_dataset import RagDataset
from src.schemas.student_search_result import StudentSearchResults


def rag_metrics_recall(
    rag_dataset: RagDataset,
    st_search_results: StudentSearchResults,
    top_k: int
) -> None:
    """
    RAG metrics with recall@k metric, for retrieval evaluation.

    Args:
        rag_dataset: :class::RagDataset for the ground truth resources.
        st_search_results: :class::StudentSearchResults
        the student search results resources.
        top_k: an integer of the top-k retrieved resources.

    Returns:
        None
    """
    answered_questions: list[AnsweredQuestion] = rag_dataset.rag_questions
    search_results: list[MinimalSearchResults] = st_search_results.search_results

    for i in search_results:
        qu_id = i.question_id
        question = i.question
        sources = i.retrieved_sources

        ground_truth_sources = []
        for source in answered_questions:
            s_qu_id = source.question_id
            if s_qu_id == qu_id:
                ground_truth_sources.append(source.sources)

        for i, source in enumerate(sources):
            if i == top_k:
                break
            
            
        
    