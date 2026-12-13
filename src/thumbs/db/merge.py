import polars as pl

from thumbs.identifiers import clean_identifier


def build_contact_lookup(
    contacts: pl.DataFrame, phones: pl.DataFrame, emails: pl.DataFrame
) -> pl.DataFrame:
    """One row per identifier (phone/email) -> contact name."""
    return (
        pl.concat([phones, emails])
        .filter(pl.col("identifier").is_not_null() & (pl.col("identifier") != ""))
        .join(contacts, on="contact_id", how="inner")
        .unique(subset=["identifier"], keep="first", maintain_order=True)
        .drop("contact_id")
    )


def merge_messages(
    message: pl.DataFrame,
    handle: pl.DataFrame,
    chat_message: pl.DataFrame,
    chat: pl.DataFrame,
    contact_lookup: pl.DataFrame,
) -> pl.DataFrame:
    return (
        message.join(handle, on="handle_id", how="left")
        .join(chat_message, left_on="ROWID", right_on="message_id", how="left")
        .join(chat, on="chat_id", how="left")
        .with_columns(
            pl.when(pl.col("handle").is_null() & pl.col("is_group").fill_null(False))
            .then(None)
            .otherwise(clean_identifier(pl.coalesce("handle", "chat_identifier")))
            .alias("join_key")
        )
        .join(contact_lookup, left_on="join_key", right_on="identifier", how="left")
        .drop("join_key", "chat_identifier")
    )
