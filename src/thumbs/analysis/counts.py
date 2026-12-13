import polars as pl


def count_by(
    messages: pl.DataFrame, *columns: str, from_me: bool | None = None
) -> pl.DataFrame:
    """Row counts per group, largest first. from_me=True/False restricts to one side."""
    if from_me is not None:
        messages = messages.filter(pl.col("is_from_me") == from_me)
    return (
        messages.group_by(*columns)
        .len()
        .sort("len", *columns, descending=[True, *[False] * len(columns)])
    )