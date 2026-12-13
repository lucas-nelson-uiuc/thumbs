import polars as pl
from thumbs.constants import EMOJI


def is_emoji(column: str = "text") -> pl.Expr:
    return pl.col(column).str.contains(EMOJI)
