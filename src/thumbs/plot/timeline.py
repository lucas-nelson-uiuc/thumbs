import polars as pl

from thumbs.analysis.activity import daily_counts
from thumbs.plot._types import PlotType


def plot_timeline(messages: pl.DataFrame, plot_type: PlotType = "point", **kwargs):
    """Messages per day, split by sender."""
    data = daily_counts(messages)
    return getattr(data.plot, plot_type)(x="date", y="len", color="sender", **kwargs)