"""
The augumenter its job is to assemble between the instruction,
question and the chunks into a ready chat template for the LLM.
"""
from transformers import AutoTokenizer


def augument(
    question: str,
    chunks: list[str],
    tokenizer: AutoTokenizer,
    model_context_window_size: int
) -> list[dict[str, str]]:
    """
    The augumenter function prepare the context window string.

    Args:
        instruction: The instruction string give to the model.
        question: The user query.
        chunks: A list of the relevent chunk snippets
        retrieved from the knowledge base.

    Returns:
        The ready to tokenize string.
    """

    instruction = """
You are an expert
AI assistant tasked with answering user questions accurately
using ONLY the provided Context.
If the context does not contain the answer,
or if the user asks a random/nonsense question,
reply:'I am only responsible to answer questions about vLLM.'
    """

    messages: list[dict[str, str]] = []

    buffer = 50  # for model tokenizer special tokens
    instru_input_ids_sum = len(tokenizer.encode(instruction))
    question_input_ids_sum = len(tokenizer.encode(question))

    available_size = model_context_window_size - (
        instru_input_ids_sum +
        question_input_ids_sum +
        buffer
    )

    valid_chunks: list[str] = []
    actual_len: int = 0
    for c in chunks:
        c_input_ids_len = len(tokenizer.encode(c))
        if (actual_len + c_input_ids_len) < available_size:
            valid_chunks.append(c)
            # +1 for the newline character
            actual_len += (c_input_ids_len + 1)
        else:
            break

    context_string: str = "\n".join(valid_chunks)

    messages = [
        {"role": "system", "content": instruction},
        {
            "role": "user",
            "content": (
                f"Context:\n{context_string}\nQuestions: {question}"
            )
        }
    ]

    return messages
