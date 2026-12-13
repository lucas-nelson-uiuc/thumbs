# src/thumbs/constants.py
from functools import lru_cache

EMOJI: str = r"\p{Extended_Pictographic}"


@lru_cache(maxsize=1)
def get_stopwords() -> frozenset[str]:
    """English stopwords; downloads the nltk corpus on first use if missing."""
    import nltk
    from nltk.corpus import stopwords

    try:
        words = stopwords.words("english")
    except LookupError:
        nltk.download("stopwords", quiet=True)
        words = stopwords.words("english")
    return frozenset(words)
