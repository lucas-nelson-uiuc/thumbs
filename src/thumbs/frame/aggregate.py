import polars as pl


def aggregate_length(message: pl.DataFrame, *column: str):
    return (
        message.filter(pl.col("is_from_me"))
        .group_by(*column)
        .len()
        .sort("len", *column, descending=True)
    )
