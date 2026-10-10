from src.index.tokenizer.tokenizer import tokenizer


def tok(text: str) -> list[str]:
    return tokenizer((0, len(text)), text)


def test_lowercases():
    assert tok("LoRA Adapters") == ["lora", "adapters"]


def test_strips_punctuation():
    assert tok("Hello, world! (yes)") == ["hello", "world", "yes"]


def test_snake_case_gives_whole_and_parts():
    t = tok("max_lora_rank")
    assert "max_lora_rank" in t
    for part in ("max", "lora", "rank"):
        assert part in t


def test_plain_word_is_not_duplicated():
    assert tok("scheduler").count("scheduler") == 1


def test_numbers_are_tokens():
    assert "8000" in tok("port 8000")


def test_span_selects_substring():
    text = "alpha beta gamma"
    assert tokenizer((6, 10), text) == ["beta"]


def test_empty_and_symbols_only():
    assert tok("") == []
    assert tok("!!! --- ???") == []


def test_no_empty_tokens():
    assert "" not in tok("a__b  __init__ _x_")


def test_query_and_chunk_use_same_rule():
    """Retrieval only works if both sides tokenize identically."""
    assert tok("create_dummy_lora_weights") == tok("CREATE_DUMMY_LORA_WEIGHTS")
