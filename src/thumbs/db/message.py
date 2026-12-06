import polars as pl
from polars import selectors as cs

from thumbs.enums import Message
from thumbs.expr import decode_body, convert_epoch_ms


def transform_message(data: pl.DataFrame):
    return data.with_columns(
        pl.col("attributedBody")
        .map_elements(decode_body, return_dtype=pl.String)
        .alias("text"),
        convert_epoch_ms("date"),
        convert_epoch_ms("date_read"),
        convert_epoch_ms("date_delivered"),
        cs.matches("(is|was)_*").cast(pl.Boolean),
        (
            pl.col("associated_message_type").replace_strict(
                {v.value: k for k, v in Message._member_map_.items()},
                default="other",
                return_dtype=pl.String,
            )
        ),
    )
