import re


def tokenizer(
    chunk: tuple[int,int],
    raw_text: str
) -> list[str]:
    """Union the two extracts"""
    if not len(raw_text):
        return []
    # lowercase the text
    text = raw_text[chunk[0]:chunk[1]].lower()

    tokens1 = re.findall(r"[a-zA-Z0-9_]+", text)

    # we only include the tokens that includes the `_`
    text2 = " ".join([token for token in tokens1 if '_' in token])
    
    tokens2 = re.findall(r"[a-zA-Z0-9]+", text2)

    return tokens1 + tokens2
