import functools

import polars as pl

from thumbs.db import transform as t
from thumbs.db.connect import connect
from thumbs.db.merge import build_contact_lookup, merge_messages
from thumbs.enums import Database
from thumbs.paths import database_paths

MESSAGE_COLUMNS = (
    "ROWID", "handle_id", "text", "attributedBody", "date", "date_read",
    "date_delivered", "date_edited", "date_retracted", "is_from_me", "is_read",
    "is_sent", "was_delivered_quietly", "was_detonated", "part_count",
    "associated_message_type",
)


def load_contact_lookup() -> pl.DataFrame:
    # Z_PK is only unique within one AddressBook file, so build per source
    lookups = []
    for src in database_paths(Database.CONTACTS):
        contacts = connect(
            "record", source=src, transform=t.transform_record,
            include=("Z_PK", "ZFIRSTNAME", "ZLASTNAME", "ZORGANIZATION"),
        )
        phones = connect(
            "phone_number", source=src, transform=t.transform_phones,
            include=("ZOWNER", "ZFULLNUMBER"),
        )
        emails = connect(
            "email_address", source=src, transform=t.transform_emails,
            include=("ZOWNER", "ZADDRESSNORMALIZED"),
        )
        lookups.append(build_contact_lookup(contacts, phones, emails))
    return pl.concat(lookups).unique(subset=["identifier"], keep="first", maintain_order=True)


def load_messages(timezone: str | None = None) -> pl.DataFrame:
    message = connect(
        "message",
        include=MESSAGE_COLUMNS,
        transform=functools.partial(t.transform_message, timezone=timezone),
    )
    return merge_messages(
        message=message,
        handle=connect("handle", include=("ROWID", "id"), transform=t.transform_handle),
        chat_message=connect("chat_message_join", transform=t.transform_chat_message),
        chat=connect("chat", transform=t.transform_chat),
        contact_lookup=load_contact_lookup(),
    )
