import polars as pl


def plot_by_attribute(chat: pl.DataFrame):
    return chat.group_by(pl.col(""))
