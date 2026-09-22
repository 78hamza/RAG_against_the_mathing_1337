import re


STOP_WORDS = {
    "a", "an", "the",
    "and", "or", "but", "if", "then",
    "of", "to", "in", "on", "at", "by", "for", "from", "with",
    "as", "is", "are", "was", "were", "be", "been", "being",
    "am",
    "do", "does", "did",
    "this", "that", "these", "those",
    "it", "its",
    "i", "me", "my", "mine",
    "you", "your", "yours",
    "he", "him", "his",
    "she", "her", "hers",
    "we", "us", "our", "ours",
    "they", "them", "their", "theirs",
    "what", "which", "who", "whom", "whose",
    "how", "when", "where", "why",
    "can", "could", "may", "might",
    "will", "would", "shall", "should",
    "have", "has", "had",
    "not", "no",
}


def tokenizer(
    chunk: tuple[int, int],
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

    batch1 = tokens1 + tokens2
 
    batch2 = [token for token in batch1 if token not in STOP_WORDS]

    return batch2
