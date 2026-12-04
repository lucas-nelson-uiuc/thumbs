import marimo

__generated_with = "0.26.1"
app = marimo.App(width="full")


@app.cell
def _():
    import polars as pl
    import marimo as mo

    from thumbs.connect import connect
    from thumbs.constants import DEFAULT_DATABASE
    from thumbs.enums import Message

    return DEFAULT_DATABASE, Message, connect, pl


@app.cell
def _(connect):
    data = connect()


@app.cell
def _(DEFAULT_DATABASE, pl):
    tables = pl.read_database_uri(
        "SELECT name FROM sqlite_master WHERE type = 'table' ORDER BY name",
        f"sqlite://{DEFAULT_DATABASE}",
    )

    with pl.Config(set_tbl_rows=50, set_fmt_str_lengths=120):
        print(tables)


@app.cell
def _(DEFAULT_DATABASE, Message, pl):
    from thumbs.decode import decode_body

    def convert_epoch_ms(column: str):
        return (
            (
                pl.when(pl.col(column) > 0)
                .then(
                    (pl.col(column) // 1_000_000 + 978_307_200_000).cast(
                        pl.Datetime("ms")
                    )
                )
                .otherwise(None)
            )
            .dt.replace_time_zone("UTC")
            .dt.convert_time_zone("America/Chicago")
        )

    handle = pl.read_database_uri(
        f"SELECT * FROM handle",
        f"sqlite://{DEFAULT_DATABASE}",
    ).unique(subset="id")
    message = pl.read_database_uri(
        f"SELECT * FROM message",
        f"sqlite://{DEFAULT_DATABASE}",
    ).with_columns(
        pl.col("attributedBody").map_elements(
            decode_body, return_dtype=pl.String
        ),
        convert_epoch_ms("date"),
        convert_epoch_ms("date_read"),
        convert_epoch_ms("date_delivered"),
        (
            pl.col("associated_message_type").replace_strict(
                {v.value: k for k, v in Message._member_map_.items()},
                default="other",
                return_dtype=pl.String,
            )
        ),
    )
    return handle, message


@app.cell
def _(handle, message, pl):
    result = message.join(
        handle,
        left_on=pl.col("handle_id"),
        right_on=pl.col("ROWID"),
        how="left",
    ).select(
        pl.col("handle_id"),
        pl.col("id"),
        pl.col("attributedBody"),
        pl.col("date"),
        pl.col("date_read"),
        pl.col("date_delivered"),
        pl.col("is_from_me"),
        pl.col("is_read"),
        pl.col("is_sent"),
        pl.col("was_delivered_quietly"),
        pl.col("date_retracted"),
        pl.col("date_edited"),
        pl.col("was_detonated"),
        pl.col("part_count"),
        pl.col("associated_message_type"),
    )
    result
    return (result,)


@app.cell
def _(pl, result):
    import re

    NAMES = (
        "Spencer",
        "Maddy",
        "Maddie",
        "Katie",
        "Kailey",
        "Kogen",
        "Matt",
    )

    (
        result.filter(pl.col("date").dt.year() == 2026)
        .filter(pl.col("id").str.contains("6308535241"))
        .filter(pl.col("associated_message_type") == "MESSAGE")
        .with_columns(
            name=pl.lit(NAMES),
            n=pl.concat_list(
                [
                    pl.col("attributedBody").str.count_matches(
                        rf"(?i)\b{re.escape(n)}\b"
                    )
                    for n in NAMES
                ]
            ),
        )
        .explode(["name", "n"])
        .group_by("name")
        .agg(count=pl.col("n").sum())
        .sort("count", descending=True)
    )


@app.cell
def _(pl, result):
    def compare_message_type(compare_to: str):
        return (
            result.filter(pl.col("id").str.contains(compare_to))
            .group_by(
                pl.when(pl.col("is_from_me") == 1)
                .then(pl.lit("Me"))
                .otherwise(pl.lit("Other"))
                .alias("is_from_me"),
                "associated_message_type",
            )
            .len()
            .pivot(
                on="is_from_me",
                index="associated_message_type",
                values="len",
            )
            .sort("associated_message_type")
        )

    compare_message_type(compare_to="6308535241")


@app.cell
def _(pl, result):
    def compare_dates(compare_to: str):
        return (
            result.filter(pl.col("id").str.contains(compare_to))
            .group_by(
                pl.when(pl.col("is_from_me") == 1)
                .then(pl.lit("Me"))
                .otherwise(pl.lit("Other"))
                .alias("is_from_me"),
                pl.col("date").dt.date(),
            )
            .len()
        )

    def plot_history(compare_to: str):
        data = compare_dates(compare_to=compare_to)
        return (
            data.sort("date").plot.point(x="date", y="len", color="is_from_me")
            # .bar(x="date", y="len", color="is_from_me")
            # .line(x="date", y="len", color="is_from_me")
        )

    plot_history(compare_to="6308535241")
    return (compare_dates,)


@app.cell
def _(compare_dates, pl):
    (
        compare_dates(compare_to="6308535241")
        .pivot(on="is_from_me", index="date", values="len")
        .fill_null(0)
        .with_columns(
            diff=(pl.col("Me").cast(pl.Int64) - pl.col("Other").cast(pl.Int64))
        )
        .filter(
            (pl.col("diff") == pl.col("diff").max())
            | (pl.col("diff") == pl.col("diff").min())
        )
    )


@app.cell
def _(pl, result):
    import datetime

    result.filter(pl.col("id").str.contains("6308535241")).filter(
        pl.col("date").dt.date() == datetime.date(2026, 9, 30)
    ).sort("date")


@app.cell
def _(pl, result):
    result.filter(pl.col("attributedBody") == pl.lit("You fuck with lamb?"))


if __name__ == "__main__":
    app.run()
