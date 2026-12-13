# src/thumbs/db/transform.py
import polars as pl
from polars import selectors as cs

from thumbs.enums import Message
from thumbs.expr import convert_epoch_ms, decode_body
from thumbs.identifiers import clean_identifier

DATE_COLUMNS = ("date", "date_read", "date_delivered", "date_edited", "date_retracted")
_REACTION_NAMES = {m.value: m.name for m in Message}


def transform_message(data: pl.DataFrame, timezone: str | None = None) -> pl.DataFrame:
    decoded = pl.col("attributedBody").map_elements(decode_body, return_dtype=pl.String)
    return (
        data.with_columns(
            # newer macOS stores text only in attributedBody; older rows only in text
            pl.coalesce(pl.col("text"), decoded).alias("text"),
            *[convert_epoch_ms(c, timezone=timezone) for c in DATE_COLUMNS if c in data.columns],
            cs.matches(r"^(is|was)_").cast(pl.Boolean),
            pl.col("associated_message_type").replace_strict(
                _REACTION_NAMES, default="other", return_dtype=pl.String
            ),
        )
        .with_columns(  # separate call: needs is_from_me already cast to bool
            sender=pl.when(pl.col("is_from_me")).then(pl.lit("Me")).otherwise(pl.lit("Other"))
        )
        .drop("attributedBody")
    )


def transform_handle(data: pl.DataFrame) -> pl.DataFrame:
    return data.select(pl.col("ROWID").alias("handle_id"), pl.col("id").alias("handle"))


def transform_chat(data: pl.DataFrame) -> pl.DataFrame:
    return data.select(
        pl.col("ROWID").alias("chat_id"),
        pl.col("guid").alias("chat_guid"),
        "chat_identifier",
        pl.col("display_name").alias("chat_name"),
    ).with_columns(is_group=pl.col("chat_guid").str.contains(r";\+;"))


def transform_chat_message(data: pl.DataFrame) -> pl.DataFrame:
    return data.select("message_id", "chat_id").unique(subset=["message_id"], keep="first")


def transform_record(data: pl.DataFrame) -> pl.DataFrame:
    return (
        data.rename(
            {
                "Z_PK": "contact_id",
                "ZFIRSTNAME": "first_name",
                "ZLASTNAME": "last_name",
                "ZORGANIZATION": "organization",
            }
        )
        .with_columns(
            full=pl.concat_str(["first_name", "last_name"], separator=" ", ignore_nulls=True)
        )
        .with_columns(
            name=pl.when(pl.col("full") != "")
            .then(pl.col("full"))
            .otherwise(pl.col("organization"))
        )
        .drop("full")
        .filter(pl.col("name").is_not_null())
    )


def transform_phones(data: pl.DataFrame) -> pl.DataFrame:
    return data.select(
        pl.col("ZOWNER").alias("contact_id"),
        clean_identifier(pl.col("ZFULLNUMBER")).alias("identifier"),
    )


def transform_emails(data: pl.DataFrame) -> pl.DataFrame:
    return data.select(
        pl.col("ZOWNER").alias("contact_id"),
        clean_identifier(pl.col("ZADDRESSNORMALIZED")).alias("identifier"),
    )
