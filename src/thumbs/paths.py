from pathlib import Path

from thumbs.enums import Database

_ADDRESS_BOOK = Path.home() / "Library" / "Application Support" / "AddressBook"


def database_paths(database: Database) -> list[Path]:
    """All existing files for a database. Contacts can span several sources."""
    if database is Database.CHAT:
        found = [Path.home() / "Library" / "Messages" / "chat.db"]
    else:
        found = [
            *sorted(_ADDRESS_BOOK.glob("Sources/*/AddressBook-v22.abcddb")),
            _ADDRESS_BOOK / "AddressBook-v22.abcddb",
        ]
    paths = [p for p in found if p.exists()]
    if not paths:
        raise FileNotFoundError(
            f"No {database.name} database found. On macOS, the app needs "
            "Full Disk Access to read ~/Library/Messages."
        )
    return paths
