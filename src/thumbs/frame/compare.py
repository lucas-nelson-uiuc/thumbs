import polars as pl


def compare_message_type(message: pl.DataFrame, compare: str):
    return message.filter(pl.col("id").str.contains(compare))
