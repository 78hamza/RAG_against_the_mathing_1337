import pytest

# Adjust these imports to match your actual project.
from src.evaluator import recall_at_k


def test_recall_at_k_all_relevant_found() -> None:
    retrieved = ["a", "b", "c"]
    expected = ["a", "b"]

    assert recall_at_k(retrieved, expected, k=3) == 1.0


def test_recall_at_k_none_found() -> None:
    retrieved = ["a", "b"]
    expected = ["c", "d"]

    assert recall_at_k(retrieved, expected, k=2) == 0.0


def test_recall_at_k_partial_match() -> None:
    retrieved = ["a", "x", "c"]
    expected = ["a", "b", "c"]

    assert recall_at_k(retrieved, expected, k=3) == pytest.approx(2 / 3)


def test_recall_at_k_respects_k() -> None:
    retrieved = ["x", "a", "b"]
    expected = ["a", "b"]

    assert recall_at_k(retrieved, expected, k=1) == 0.0


@pytest.mark.parametrize("k", [0, -1])
def test_recall_at_k_handles_invalid_k(k: int) -> None:
    with pytest.raises((ValueError, TypeError)):
        recall_at_k(["a"], ["a"], k=k)


def test_recall_at_k_handles_empty_expected() -> None:
    result = recall_at_k(["a", "b"], [], k=2)

    assert result == 0.0