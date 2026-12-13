import polars as pl

from thumbs.enums import Message
from thumbs.frame.filter import drop_reactions

# enum order (MESSAGE, REACT_*, REMOVE_*, other) reads better than alphabetical
_TYPE_ORDER = pl.Enum([*(m.name for m in Message), "other"])


def _per_sender() -> list[pl.Expr]:
    """One count column per side. Unlike pivot, both columns always exist,
    even when one side never sent anything."""
    return [
        (pl.col("sender") == "Me").sum().alias("Me"),
        (pl.col("sender") == "Other").sum().alias("Other"),
    ]


def daily_counts(
    messages: pl.DataFrame, wide: bool = False, include_reactions: bool = True
) -> pl.DataFrame:
    """Rows per day. Long: (sender, date, len). Wide: (date, Me, Other, diff).
    Set include_reactions=False to count only real messages, not tapbacks."""
    messages = messages.filter(pl.col("date").is_not_null())  # date <= 0 became null
    if not include_reactions:
        messages = drop_reactions(messages)

    day = pl.col("date").dt.date()
    if not wide:
        return messages.group_by("sender", day).len().sort("date", "sender")
    return (
        messages.group_by(day)
        .agg(_per_sender())
        .with_columns(diff=pl.col("Me").cast(pl.Int64) - pl.col("Other").cast(pl.Int64))
        .sort("date")
    )


def reaction_counts(messages: pl.DataFrame, reactions_only: bool = False) -> pl.DataFrame:
    """Counts per associated_message_type, one column per side."""
    if reactions_only:
        messages = messages.filter(pl.col("associated_message_type") != "MESSAGE")
    return (
        messages.group_by("associated_message_type")
        .agg(_per_sender())
        .sort(pl.col("associated_message_type").cast(_TYPE_ORDER, strict=False))
    )