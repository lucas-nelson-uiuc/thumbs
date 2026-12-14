from collections.abc import Collection

import polars as pl

from thumbs.nlp import get_stopwords


def remove_stopwords(
    words: pl.DataFrame, column: str = "text", stopwords: Collection[str] | None = None
) -> pl.DataFrame:
    stop = list(get_stopwords() if stopwords is None else stopwords)
    word = pl.col(column).str.to_lowercase().str.replace_all("\u2019", "'")
    return words.filter(~word.is_in(stop).fill_null(False))

def replace_patterns(words: pl.DataFrame):
    return words.with_columns(text=pl.col("text").str.to_lowercase().str.replace_all(r"[^\w\s]", "")
        .str.replace_all(r"\bim\b", "i am")
        .str.replace_all(r"\blmk\b", "let me know"))
