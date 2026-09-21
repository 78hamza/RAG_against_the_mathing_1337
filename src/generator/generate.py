"""
    Now the pipline is:
        we load the model, tokenizer
        we prepare the string to be tokenized.
        we call the model generate method + decodes

    we have the generate that takes the input_ids
    and the decode that takes the generated ids.
"""
from transformers import AutoModelForCausalLM, AutoTokenizer
from typing import Any


def generate(
    llm: AutoModelForCausalLM,
    tokenizer: AutoTokenizer,
    messages: list[dict[str, str]]
) -> Any:
    input_ids = tokenizer.apply_chat_templetas(
    messages,
    add_generation_prompt=True,
    return_tensors="pt"
    )

    output_ids = llm.generate(input_ids, max_new_tokens=500)

    new_tokens = output_ids

    return new_tokens
    

    