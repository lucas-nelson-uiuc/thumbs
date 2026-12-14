import marimo

__generated_with = "0.26.1"
app = marimo.App(width="full")


@app.cell
def _():
    import altair as alt

    from thumbs import load_messages
    from thumbs.analysis import (
        count_by,
        daily_counts,
        reaction_counts,
        scoreboard,
        unmatched_summary,
    )
    from thumbs.frame import (
        filter_contact,
        filter_dates,
        drop_unknown_contacts,
    )
    from thumbs.frame.filter import drop_reactions
    from thumbs.plot import plot_by, plot_timeline

    alt.data_transformers.disable_max_rows()
    return (
        count_by,
        daily_counts,
        drop_reactions,
        drop_unknown_contacts,
        filter_contact,
        load_messages,
        plot_by,
        plot_timeline,
        reaction_counts,
        scoreboard,
        unmatched_summary,
    )


@app.cell
def _():
    TIMEZONE = "America/Chicago"
    HANDLE = "6308535241"
    return HANDLE, TIMEZONE


@app.cell
def _(TIMEZONE, drop_unknown_contacts, load_messages):
    raw = load_messages(timezone=TIMEZONE)
    messages = raw.pipe(drop_unknown_contacts)
    return messages, raw


@app.cell
def _(messages, scoreboard):
    scoreboard(messages, compare=True, include_reactions=False)


@app.cell
def _(raw, unmatched_summary):
    unmatched_summary(raw)


@app.cell
def _(HANDLE, filter_contact, messages):
    contact_all = filter_contact(messages, handle=HANDLE)
    (
        contact_all.group_by("associated_message_type", "is_from_me")
        .len()
        .sort("len", descending=True)
        .pivot(on="is_from_me", index="associated_message_type")
    )
    return (contact_all,)


@app.cell
def _(contact_all, drop_reactions):
    contact = drop_reactions(contact_all)
    return (contact,)


@app.cell
def _(contact, plot_by):
    plot_by(contact, "hour", color="sender")


@app.cell
def _(contact, plot_by):
    plot_by(contact, "year", "month", color="sender")


@app.cell
def _(contact, plot_by):
    plot_by(contact, "weekday", color="sender")


@app.cell
def _(contact, plot_timeline):
    plot_timeline(contact)


@app.cell
def _(contact, daily_counts):
    daily_counts(contact, wide=True)


@app.cell
def _(contact_all, reaction_counts):
    reaction_counts(contact_all, reactions_only=True)


@app.cell
def _(count_by, messages):
    count_by(messages, "chat_name")


@app.cell
def _(messages):
    import polars as pl

    (
        messages.filter(pl.col("chat_name") == pl.lit("FAM JAM"))
        .filter(pl.col("date").dt.year() == 2026)
        .filter(pl.col("handle").str.contains("7877"))
        .sample(n=5)
    )


if __name__ == "__main__":
    app.run()
