from typing import Callable, Sequence

import polars as pl

from thumbs.enums import Database, Table


def connect(
    table: str,
    transform: Callable | None = None,
    exclude: Sequence[str] | None = None,
) -> pl.DataFrame:
    t = Table[table.upper()]
    uri = f"sqlite://{t.database.value}"

    if exclude:
        names = pl.read_database_uri(
            f"SELECT name FROM pragma_table_info('{t.table}')", uri
        )["name"]
        select = ", ".join(f'"{c}"' for c in names if c not in exclude)
    else:
        select = "*"

    data = pl.read_database_uri(f'SELECT {select} FROM "{t.table}"', uri)
    return transform(data) if transform else data


def list_tables(database: str) -> pl.DataFrame:
    uri = f"sqlite://{Database[database.upper()].value}"
    return pl.read_database_uri(
        "SELECT name FROM sqlite_master WHERE type = 'table' ORDER BY name",
        uri,
    )
