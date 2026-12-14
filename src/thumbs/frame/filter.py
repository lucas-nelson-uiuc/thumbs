# src/thumbs/frame/filter.py
from datetime import date

import polars as pl

from thumbs.enums import Message
from thumbs.identifiers import clean_identifier


def filter_contact(
    messages: pl.DataFrame,
    *,
    handle: str | None = None,
    name: str | None = None,
) -> pl.DataFrame:
    """Keep messages for one person. `handle` is a phone/email (any format),
    `name` is a case-insensitive substring of the contact name."""
    if handle is not None:
        messages = messages.filter(
            clean_identifier(pl.col("handle")) == clean_identifier(pl.lit(handle))
        )
    if name is not None:
        messages = messages.filter(
            pl.col("name").str.to_lowercase().str.contains(name.lower(), literal=True)
        )
    return messages


def filter_dates(
    messages: pl.DataFrame, start: date | None = None, end: date | None = None
) -> pl.DataFrame:
    """Inclusive date range, compared in the timezone the data was loaded with."""
    day = pl.col("date").dt.date()
    if start is not None:
        messages = messages.filter(day >= start)
    if end is not None:
        messages = messages.filter(day <= end)
    return messages


def filter_message_type(messages: pl.DataFrame, message_type: int | str | Message):
    if isinstance(message_type, int):
        message_type = next(
            k for k, v in Message._member_map_.items() if v.value == message_type
        )
    elif isinstance(message_type, Message):
        message_type = next(
            k for k, v in Message.__members__.items() if v == message_type
        )

    return messages.filter(pl.col("associated_message_type") == pl.lit(message_type))


def drop_reactions(messages: pl.DataFrame) -> pl.DataFrame:
    """Keep real messages only, dropping tapbacks and their removals."""
    return messages.filter(pl.col("associated_message_type") == "MESSAGE")

def drop_unknown_contacts(messages: pl.DataFrame) -> pl.DataFrame:
    """Remove messages from unknown contacts."""
    return messages.filter(pl.col("name") != pl.lit("Unknown"))
