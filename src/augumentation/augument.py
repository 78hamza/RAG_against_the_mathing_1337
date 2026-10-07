"""
The augumenter its job is to assemble between the instruction,
question and the chunks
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
reply:'I am only trained to answer questions about vLLM.'
    """

    messages: list[dict[str, str]] = []

    instru_input_ids_sum = len(tokenizer.encode(instruction))
    question_input_ids_sum = len(tokenizer.encode(question))

    available_size = model_context_window_size - (instru_input_ids_sum + question_input_ids_sum)

    chunks_str = ""
    for i, c in enumerate(chunks):
        chunks_str_input_ids_sum = len(tokenizer.encode(chunks_str))
        c_input_ids_sum = len(tokenizer.encode(c))
        if (c_input_ids_sum + chunks_str_input_ids_sum) <= available_size:
            chunks_str += c
            if i < len(chunks) - 1:
                chunks_str += '\n'

    messages.append({"role":"system", "content": instruction})
    print(instruction)
    messages.append({"role":"user", "content": chunks_str})
    messages.append({"role":"user", "content": question})
    return messages
