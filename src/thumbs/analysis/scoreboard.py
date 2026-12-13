import polars as pl

from thumbs.frame.filter import drop_reactions


def scoreboard(
    messages: pl.DataFrame,
    compare: bool = False,
    include_reactions: bool = True,
    top: int | None = None,
) -> pl.DataFrame:
    """Texts per contact, most first.

    compare=True adds `Me` and `Other` columns (sent vs. received).
    include_reactions=False counts real messages only, not tapbacks.
    top limits the result to the n biggest rows.
    """
    if not include_reactions:
        messages = drop_reactions(messages)

    # Unmatched contacts used to collapse into one null group; label them by handle instead.
    person = pl.coalesce("name", "handle").fill_null("Unknown").alias("name")
    sent = pl.col("sender") == "Me"

    result = (
        messages.group_by(person)
        .agg(
            pl.len().alias("Number of Texts"),
            *(
                [sent.sum().alias("Me"), (~sent).sum().alias("Other")]
                if compare
                else []
            ),
            pl.col("date").min().dt.date().alias("Oldest Text"),
            pl.col("date").max().dt.date().alias("Newest Text"),
        )
        .sort("Number of Texts", "name", descending=[True, False])
    )
    return result.head(top) if top else result