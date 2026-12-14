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
    return drop_unknown_contacts, filter_contact, load_messages, nltk, pl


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
def _(data, nltk, pl):
    import functools
    import re
    import string

    from nltk.stem import WordNetLemmatizer
    from nltk.tokenize import sent_tokenize, word_tokenize

    from thumbs.nlp import get_stopwords

    # nltk.download("punkt_tab")
    lemmatizer = WordNetLemmatizer()
    stopwords = get_stopwords()

    def tokenize_and_lemmatize(text: str) -> list[str]:
        return [lemmatizer.lemmatize(w) for w in word_tokenize(text)]

    words = (
        data.filter(pl.col("associated_message_type") == "MESSAGE")
        .select(
            "handle",
            "name",
            "sender",
            "date",
            # pl.col("text")
            # .map_elements(sent_tokenize, return_dtype=pl.List(pl.String))
            # .alias("sentence"),
            pl.col("text")
            .str.to_lowercase()
            .str.replace_all(r"[^\w\s]", "")
            .map_elements(
                tokenize_and_lemmatize, return_dtype=pl.List(pl.String)
            )
            .alias("word"),
        )
        .explode("word")
        .join(pl.DataFrame({"word": list(stopwords)}), on="word", how="anti")
        .select("word")
        .to_series()
        .to_list()
    )
    text = nltk.Text(words)
    text.collocations()


if __name__ == "__main__":
    app.run()
