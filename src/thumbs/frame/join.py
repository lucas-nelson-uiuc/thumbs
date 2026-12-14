import polars as pl

from thumbs.nlp import get_stopwords

def remove_stopwords(data: pl.DataFrame, column: str = "word"):
    stopwords = pl.DataFrame({column: list(get_stopwords())})
    return data.join(stopwords, on=column, how="anti")
