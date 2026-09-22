"""
    Now the pipline is:
        we load the model, tokenizer
        we prepare the string to be tokenized.
        we call the model generate method + decodes

    we have the generate that takes the input_ids
    and the decode that takes the generated ids.
"""
from transformers import AutoModelForCausalLM, AutoTokenizer
import re
from typing import Any


def generate(
    llm: AutoModelForCausalLM,
    tokenizer: AutoTokenizer,
    messages: list[dict[str, str]]
) -> Any:
    input_ids = tokenizer.apply_chat_template(
    messages,
    add_generation_prompt=True,
    return_tensors="pt"
    )['input_ids']

    input_length = input_ids.shape[1]
    output_ids = llm.generate(input_ids, max_new_tokens=1000)

    decoded_output = tokenizer.batch_decode(
        output_ids[:, input_length:],
        skip_special_tokens=True
    )[0]

    print(type(decoded_output))
    # res = [
    #     re.sub(r'<think>.*?</think>', '',
    #     text, flags=re.DOTALL).strip()
    #     for text in decoded_output
    # ]
    res = decoded_output
    return res
