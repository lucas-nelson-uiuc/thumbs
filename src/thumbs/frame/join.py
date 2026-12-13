import polars as pl

from thumbs.constants import get_stopwords

def remove_stopwords(data: pl.DataFrame):
    stopwords = pl.DataFrame({"text": get_stopwords()})
    return data.join(stopwords, on="text", how="anti")
