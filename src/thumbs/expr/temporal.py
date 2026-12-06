import polars as pl


def convert_epoch_ms(column: str, timezone: str | None = None):
    expr = (
        pl.when(pl.col(column) > 0)
        .then((pl.col(column) // 1_000_000 + 978_307_200_000).cast(pl.Datetime("ms")))
        .otherwise(None)
    )
    if timezone is not None:
        expr = expr.dt.replace_time_zone("UTC").dt.convert_time_zone(timezone)

    return expr
