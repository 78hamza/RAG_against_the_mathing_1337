from unittest.mock import Mock

import pytest

# Adjust these imports to match your actual project.
from src.augmenter import Augmenter


@pytest.fixture
def augmenter() -> Augmenter:
    tokenizer = Mock()
    model = Mock()

    return Augmenter(
        tokenizer=tokenizer,
        model=model,
    )


def test_answer_returns_non_empty_result(augmenter: Augmenter) -> None:
    augmenter.model.generate.return_value = [[1, 2, 3]]
    augmenter.tokenizer.decode.return_value = "LoRA uses low-rank adaptation."

    answer = augmenter.augment(
        "What is LoRA?",
        ["LoRA uses low-rank adaptation."],
        model_context_window_size=2048,
    )

    assert answer
    assert isinstance(answer, str)


def test_answer_uses_provided_context(augmenter: Augmenter) -> None:
    context = ["LoRA adapts model weights using low-rank matrices."]
    augmenter.model.generate.return_value = [[1, 2, 3]]
    augmenter.tokenizer.decode.return_value = "LoRA uses low-rank matrices."

    augmenter.augment(
        "What is LoRA?",
        context,
        model_context_window_size=2048,
    )

    augmenter.tokenizer.apply_chat_template.assert_called()


def test_answer_handles_empty_context(augmenter: Augmenter) -> None:
    augmenter.model.generate.return_value = [[1, 2, 3]]
    augmenter.tokenizer.decode.return_value = "Insufficient context."

    answer = augmenter.augment(
        "What is LoRA?",
        [],
        model_context_window_size=2048,
    )

    assert isinstance(answer, str)


def test_answer_rejects_empty_question(augmenter: Augmenter) -> None:
    with pytest.raises((ValueError, TypeError)):
        augmenter.augment(
            "",
            ["Some context."],
            model_context_window_size=2048,
        )