import polars as pl

from thumbs.plot._types import PlotType


def plot_by(
    messages: pl.DataFrame,
    *attributes: str,
    plot_type: PlotType = "bar",
    date_column: str = "date",
    color: str | None = None,
    **kwargs,
):
    """Count messages grouped by `dt` attributes ("hour", "weekday", "year", "month"...)
    and return an Altair chart. Several attributes become one label like "2024-03".
    `color` splits the counts by a column, e.g. "sender"."""
    if not attributes:
        raise ValueError("At least one attribute is required.")
    if color is not None and color not in messages.columns:
        raise ValueError(f"color column {color!r} not in data: {messages.columns}")

    split = [color] if color else []
    counts = (
        messages.group_by(
            *[getattr(pl.col(date_column).dt, a)().alias(a) for a in attributes], *split
        )
        .len()
        .sort(*attributes, *split)
    )

    if len(attributes) == 1:
        x = attributes[0]
    else:
        x = "-".join(attributes)
        counts = counts.with_columns(
            pl.concat_str(
                [pl.col(a).cast(pl.String).str.zfill(2) for a in attributes], separator="-"
            ).alias(x)
        )

    if color:
        kwargs["color"] = color
    return getattr(counts.plot, plot_type)(x=x, y="len", **kwargs)