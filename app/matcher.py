from app.models import ExtractedFields, Transaction

_AMOUNT_TOLERANCE = 0.01  # one cent — guards against float representation drift


def _fields_match(extracted: ExtractedFields, txn: Transaction) -> bool:
    if any(
        f is None
        for f in [
            extracted.amount,
            extracted.date,
            extracted.card_last4,
            extracted.transaction_number,
        ]
    ):
        return False

    return (
        abs(extracted.amount - txn.amount) <= _AMOUNT_TOLERANCE
        and extracted.date == txn.date
        and extracted.card_last4 == txn.card_last4
        and extracted.transaction_number == txn.transaction_number
    )


def find_match(extracted: ExtractedFields, transactions: list[Transaction]) -> Transaction | None:
    for txn in transactions:
        if _fields_match(extracted, txn):
            return txn
    return None
