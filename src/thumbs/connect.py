import polars as pl

from thumbs.constants import DEFAULT_DATABASE
from thumbs.command import refresh


def connect(refresh_copy: bool = True) -> pl.DataFrame:
    if refresh_copy or not DEFAULT_DATABASE.exists():
        refresh()
    return pl.read_database_uri("SELECT * FROM message", f"sqlite://{DEFAULT_DATABASE}")


if __name__ == "__main__":
    print(connect())
