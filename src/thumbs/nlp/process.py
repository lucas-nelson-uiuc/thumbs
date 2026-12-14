import polars as pl

from nltk.stem import WordNetLemmatizer
from nltk.tokenize import word_tokenize

from thumbs.enums import Message
from thumbs.frame.filter import filter_message_type
from thumbs.frame.text import replace_patterns


lemmatizer = WordNetLemmatizer()

def tokenize_and_lemmatize(text: str) -> list[str]:
    return [lemmatizer.lemmatize(w) for w in word_tokenize(text)]

def fetch_words(data: pl.DataFrame):
    return (
        data
        .pipe(filter_message_type, message_type=Message.MESSAGE)
        .pipe(replace_patterns)
        .with_columns(
            word=pl.col("text").map_elements(tokenize_and_lemmatize, return_dtype=pl.List(pl.String))
        )
        .explode("word")
)