from enum import Enum
from pathlib import Path


class Database(Enum):
    CHAT = Path.home() / "Library" / "Messages" / "chat.db"
    # CONTACTS = Path.home() / "Library" / "Application Support" / "AddressBook" / "AddressBook-v22.abcddb"
    CONTACTS = Path.home() / "Library" / "Application Support" / "AddressBook" / "Sources" / "A7FECC18-026E-4FD7-B08A-F2D534F4AF1E" / "AddressBook-v22.abcddb"


class Table(Enum):
    """Each member is (sqlite table name, owning database)."""

    def __init__(self, table: str, database: Database):
        self.table = table
        self.database = database

    # --- chat.db ---
    MESSAGE = ("message", Database.CHAT)
    HANDLE = ("handle", Database.CHAT)
    CHAT = ("chat", Database.CHAT)
    ATTACHMENT = ("attachment", Database.CHAT)
    CHAT_MESSAGE_JOIN = ("chat_message_join", Database.CHAT)
    CHAT_HANDLE_JOIN = ("chat_handle_join", Database.CHAT)
    MESSAGE_ATTACHMENT_JOIN = ("message_attachment_join", Database.CHAT)
    DELETED_MESSAGES = ("deleted_messages", Database.CHAT)
    SYNC_DELETED_MESSAGES = ("sync_deleted_messages", Database.CHAT)
    SYNC_DELETED_CHATS = ("sync_deleted_chats", Database.CHAT)
    SYNC_DELETED_ATTACHMENTS = ("sync_deleted_attachments", Database.CHAT)
    KVTABLE = ("kvtable", Database.CHAT)

    # --- AddressBook ---
    RECORD = ("ZABCDRECORD", Database.CONTACTS)
    PHONE_NUMBER = ("ZABCDPHONENUMBER", Database.CONTACTS)
    EMAIL_ADDRESS = ("ZABCDEMAILADDRESS", Database.CONTACTS)
    MESSAGING_ADDRESS = ("ZABCDMESSAGINGADDRESS", Database.CONTACTS)
    POSTAL_ADDRESS = ("ZABCDPOSTALADDRESS", Database.CONTACTS)
    URL_ADDRESS = ("ZABCDURLADDRESS", Database.CONTACTS)
    SOCIAL_PROFILE = ("ZABCDSOCIALPROFILE", Database.CONTACTS)
    RELATED_NAME = ("ZABCDRELATEDNAME", Database.CONTACTS)
    CONTACT_DATE = ("ZABCDCONTACTDATE", Database.CONTACTS)
    NOTE = ("ZABCDNOTE", Database.CONTACTS)
    LIKENESS = ("ZABCDLIKENESS", Database.CONTACTS)
    SERVICE = ("ZABCDSERVICE", Database.CONTACTS)
    CUSTOM_PROPERTY = ("ZABCDCUSTOMPROPERTY", Database.CONTACTS)
    CUSTOM_PROPERTY_VALUE = ("ZABCDCUSTOMPROPERTYVALUE", Database.CONTACTS)
    DATE_COMPONENTS = ("ZABCDDATECOMPONENTS", Database.CONTACTS)
    CONTACT_INDEX = ("ZABCDCONTACTINDEX", Database.CONTACTS)
    DISTRIBUTION_LIST_CONFIG = ("ZABCDDISTRIBUTIONLISTCONFIG", Database.CONTACTS)
    DELETED_RECORD_LOG = ("ZABCDDELETEDRECORDLOG", Database.CONTACTS)
    UNIFIED_CONTACT_INFO = ("ZCNCDUNIFIEDCONTACTINFO", Database.CONTACTS)
    ADDRESSING_GRAMMAR = ("ZABCDADDRESSINGGRAMMAR", Database.CONTACTS)
    ALERT_TONE = ("ZABCDALERTTONE", Database.CONTACTS)
    CALENDAR_URI = ("ZABCDCALENDARURI", Database.CONTACTS)
    REMOTE_LOCATION = ("ZABCDREMOTELOCATION", Database.CONTACTS)
    UNKNOWN_PROPERTY = ("ZABCDUNKNOWNPROPERTY", Database.CONTACTS)


# Convenience: tables grouped by database
Database.tables = property(lambda self: [t for t in Table if t.database is self])


class Message(Enum):
    MESSAGE = 0
    REACT_LOVE = 2000
    REACT_LIKE = 2001
    REACT_DISLIKE = 2002
    REACT_LAUGH = 2003
    REACT_EMPHASIZE = 2004
    REACT_QUESTION = 2005
    REACT_EMOJI = 2006
    REACT_STICKER = 2007
    REMOVE_LOVE = 3000
    REMOVE_LIKE = 3001
    REMOVE_DISLIKE = 3002
    REMOVE_LAUGH = 3003
    REMOVE_EMPHASIZE = 3004
    REMOVE_QUESTION = 3005
    REMOVE_EMOJI = 3006
    REMOVE_STICKER = 3007
