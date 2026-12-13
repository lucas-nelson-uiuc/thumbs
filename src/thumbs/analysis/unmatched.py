import polars as pl


def classify_unmatched(messages: pl.DataFrame) -> pl.DataFrame:
    digits = pl.col("handle").str.replace_all(r"\D", "").str.len_chars()
    return (
        messages.filter(pl.col("name").is_null())
        .with_columns(
            pl.when(pl.col("is_from_me") & pl.col("is_group")).then(pl.lit("Outgoing in group chat"))
            .when(pl.col("is_from_me")).then(pl.lit("Outgoing 1:1 to unsaved number / short code"))
            .when(pl.col("is_group")).then(pl.lit("Incoming group chat from unsaved participant"))
            .when(pl.col("handle").is_null()).then(pl.lit("Null handle (system/orphaned)"))
            .when(digits <= 6).then(pl.lit("Short code (2FA / alerts / spam)"))
            .when(pl.col("handle").str.contains("@")).then(pl.lit("Unsaved email / Apple ID"))
            .otherwise(pl.lit("Unsaved 10/11-digit number"))
            .alias("bucket")
        )
    )


def unmatched_summary(messages: pl.DataFrame) -> pl.DataFrame:
    return classify_unmatched(messages).group_by("bucket").len().sort("len", descending=True)