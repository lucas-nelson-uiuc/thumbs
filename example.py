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
    from thumbs.frame import filter_contact, filter_dates
    from thumbs.frame.filter import drop_reactions
    from thumbs.plot import plot_by, plot_timeline

    alt.data_transformers.disable_max_rows()
    return (
        count_by,
        daily_counts,
        drop_reactions,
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
def _(TIMEZONE, load_messages):
    messages = load_messages(timezone=TIMEZONE)
    return (messages,)


@app.cell
def _(messages, scoreboard):
    scoreboard(messages, compare=True, include_reactions=False, top=20)


@app.cell
def _(messages, unmatched_summary):
    unmatched_summary(messages)


@app.cell
def _(HANDLE, drop_reactions, filter_contact, messages):
    contact_all = filter_contact(messages, handle=HANDLE)
    contact = drop_reactions(contact_all)
    contact
    return contact, contact_all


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
    count_by(messages, "chat_name", from_me=True).head(10)


if __name__ == "__main__":
    app.run()
