import polars as pl


def as_boolean(column: str):
    return pl.col(column).cast(pl.Boolean)
