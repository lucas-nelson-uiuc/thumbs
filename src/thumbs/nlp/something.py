import polars as pl
import nltk

def get_words(words: pl.DataFrame):
    return words.select("word").to_series().to_list()

def get_phrases(words: list[str], **kwargs):
    text = nltk.Text(words)
    return text.collocations(**kwargs)
