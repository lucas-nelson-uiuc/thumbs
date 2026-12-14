import marimo

__generated_with = "0.26.1"
app = marimo.App(width="columns")


@app.cell
def _():
    import altair as alt
    import nltk
    import polars as pl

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
    return drop_unknown_contacts, filter_contact, load_messages


@app.cell
def _():
    TIMEZONE = "America/Chicago"
    HANDLE = "6308535241"
    return HANDLE, TIMEZONE


@app.cell
def _(TIMEZONE, drop_unknown_contacts, load_messages):
    raw = load_messages(timezone=TIMEZONE)
    messages = raw.pipe(drop_unknown_contacts)
    return (messages,)


@app.cell
def _(HANDLE, filter_contact, messages):
    data = filter_contact(messages, handle=HANDLE)
    data
    return (data,)


@app.cell
def _(data):
    from thumbs.nlp.process import fetch_words
    from thumbs.frame.join import remove_stopwords
    from thumbs.frame.text import replace_patterns
    from thumbs.nlp.something import get_words, get_phrases

    words = (
        data.pipe(replace_patterns)
        .pipe(fetch_words)
        .pipe(remove_stopwords, column="word")
    )
    get_phrases(words=get_words(words))


if __name__ == "__main__":
    app.run()
