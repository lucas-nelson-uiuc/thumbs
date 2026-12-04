# thumbs/copy.py
import shutil

from thumbs.constants import SOURCE_DATABASE, DEFAULT_DATABASE


def refresh() -> None:
    """Copy chat.db (plus WAL/SHM) into DEFAULT_DATABASE's folder."""
    DEFAULT_DATABASE.parent.mkdir(parents=True, exist_ok=True)
    for suffix in ("", "-wal", "-shm"):
        src = SOURCE_DATABASE.with_name(SOURCE_DATABASE.name + suffix)
        dst = DEFAULT_DATABASE.with_name(DEFAULT_DATABASE.name + suffix)
        if src.exists():
            shutil.copy2(src, dst)
        else:
            dst.unlink(missing_ok=True)
