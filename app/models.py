from dataclasses import dataclass, field
from enum import Enum
from typing import Optional


class ReceiptStatus(Enum):
    PENDING = "pending"
    VERIFIED = "verified"
    NOT_FOUND = "not_found"


@dataclass
class Transaction:
    amount: float
    date: str           # "YYYY-MM-DD"
    card_last4: str     # "1234"
    transaction_number: str
    raw_text: str = ""


@dataclass
class ExtractedFields:
    amount: Optional[float] = None
    date: Optional[str] = None          # "YYYY-MM-DD"
    card_last4: Optional[str] = None
    transaction_number: Optional[str] = None
    raw_response: str = ""


@dataclass
class Receipt:
    file_path: str
    status: ReceiptStatus = ReceiptStatus.PENDING
    extracted: Optional[ExtractedFields] = None
    error_message: Optional[str] = None
    matched_transaction: Optional[Transaction] = None
