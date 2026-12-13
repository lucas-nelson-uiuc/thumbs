from collections.abc import Collection

import polars as pl

from thumbs.constants import get_stopwords


def remove_stopwords(
    words: pl.DataFrame, column: str = "text", stopwords: Collection[str] | None = None
) -> pl.DataFrame:
    stop = list(get_stopwords() if stopwords is None else stopwords)
    word = pl.col(column).str.to_lowercase().str.replace_all("\u2019", "'")
    return words.filter(~word.is_in(stop).fill_null(False))
