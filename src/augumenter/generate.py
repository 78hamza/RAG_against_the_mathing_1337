from transformers import AutoModelForCausalLM, AutoTokenizer
from typing import Any


def load_model(model_name: str) -> AutoModelForCausalLM:
    model = AutoModelForCausalLM.from_pretrained(model_name)
    return model

def load_tokenizer(model_name: str) -> Any:
    """
    AutoTokenizer.from_pretrained() reads the model config,
    resolves the correct tokenizer class,
    and returns an instance of it.
    """
    tokenizer = AutoTokenizer.from_pretrained(model_name)
    return tokenizer


def main():
    model_name = "Qwen/Qwen3-0.6B"
    model = load_model(model_name)

    # tokenizer = load_tokenizer(model_name)
    print(model.config.max_position_embeddings)


if __name__ == "__main__":
    main()
