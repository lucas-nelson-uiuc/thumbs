from pathlib import Path
from typing import Callable, Sequence

import polars as pl

from thumbs.enums import Database, Table
from thumbs.paths import database_paths


def _uri(path: Path) -> str:
    return f"sqlite://{path}"


def connect(
    table: str | Table,
    *,
    source: Path | None = None,
    transform: Callable[[pl.DataFrame], pl.DataFrame] | None = None,
    include: Sequence[str] | None = None,
    exclude: Sequence[str] | None = None,
) -> pl.DataFrame:
    t = table if isinstance(table, Table) else Table[table.upper()]
    uri = _uri(source or database_paths(t.database)[0])

    if include is not None:
        select = ", ".join(f'"{c}"' for c in include)
    elif exclude is not None:
        names = pl.read_database_uri(
            f"SELECT name FROM pragma_table_info('{t.table}')", uri
        )["name"]
        select = ", ".join(f'"{c}"' for c in names if c not in exclude)
    else:
        select = "*"

    data = pl.read_database_uri(f'SELECT {select} FROM "{t.table}"', uri)
    return transform(data) if transform else data


def list_tables(database: Database, source: Path | None = None) -> pl.DataFrame:
    uri = _uri(source or database_paths(database)[0])
    return pl.read_database_uri(
        "SELECT name FROM sqlite_master WHERE type = 'table' ORDER BY name", uri
    )
