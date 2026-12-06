import marimo

__generated_with = "0.26.1"
app = marimo.App(width="full")


@app.cell
def _():
    import polars as pl
    import marimo as mo

    from thumbs.db import connect
    from thumbs.db.message import transform_message
    from thumbs.enums import Message, Table

    return connect, pl, transform_message


@app.cell
def _(connect, pl):
    (
        connect(
            table="record",
            exclude=(
                "ZCREATIONDATE",
                "ZMODIFICATIONDATE",
                "ZLASTSYNCDATE",
                "ZBIRTHDAY",
            ),
        ).select(
            "Z_PK",
            "Z_ENT",
            "ZNAME",
            "ZFIRSTNAME",
            "ZLASTNAME",
            "ZORGANIZATION",
        )
        .filter(pl.col("ZFIRSTNAME").is_not_null() & pl.col("ZLASTNAME").is_not_null())
    )
    # connect(table="phone_number")


@app.cell
def _(connect, transform_message):
    message = connect(
        database="chat", table="message", transform=transform_message
    )
    handle = connect(database="chat", table="handle")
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
        pl.col("text"),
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
        "Cam",
        "Ryley",
        "Jake",
        "Alek",
    )

    (
        result.filter(pl.col("associated_message_type") == "MESSAGE")
        .with_columns(
            name=pl.lit(NAMES),
            n=pl.concat_list(
                [
                    pl.col("text").str.count_matches(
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
        # .filter(
        #     (pl.col("diff") == pl.col("diff").max())
        #     | (pl.col("diff") == pl.col("diff").min())
        # )
        .sort("date")
    )


@app.cell
def _():
    return


@app.cell
def _(pl, result):
    (
        result.filter(pl.col("is_from_me").cast(pl.Boolean))
        .group_by("associated_message_type")
        .len()
        .sort("len", descending=True)
    )


if __name__ == "__main__":
    app.run()
