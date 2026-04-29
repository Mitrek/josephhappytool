import re
import sys
from datetime import datetime

import pdfplumber

from app.models import Transaction


class PDFParseError(Exception):
    pass


# Matches lines containing: date, card last4, transaction number, amount in R$
# Example line: 12/04/2025   COMPRA CREDITO   **** 1234   000123456   R$ 149,90
_LINE_RE = re.compile(
    r"(?P<date>\d{2}/\d{2}/\d{4})"
    r".*?"
    r"\b(?P<last4>\d{4})\b"
    r".*?"
    r"\b(?P<txn_num>\d{6,20})\b"
    r".*?"
    r"R\$\s*(?P<amount>[\d.]+,\d{2})",
    re.IGNORECASE,
)


def _normalize_date(raw: str) -> str:
    return datetime.strptime(raw, "%d/%m/%Y").strftime("%Y-%m-%d")


def _normalize_amount(raw: str) -> float:
    # "1.234,56" -> 1234.56
    return float(raw.replace(".", "").replace(",", "."))


def parse_pdf(path: str) -> list[Transaction]:
    try:
        pdf = pdfplumber.open(path)
    except Exception as e:
        raise PDFParseError(f"Cannot open PDF: {e}") from e

    transactions: list[Transaction] = []

    with pdf:
        for page in pdf.pages:
            text = page.extract_text() or ""
            for line in text.splitlines():
                m = _LINE_RE.search(line)
                if not m:
                    continue
                try:
                    txn = Transaction(
                        amount=_normalize_amount(m.group("amount")),
                        date=_normalize_date(m.group("date")),
                        card_last4=m.group("last4"),
                        transaction_number=m.group("txn_num"),
                        raw_text=line.strip(),
                    )
                    transactions.append(txn)
                except Exception:
                    continue  # skip malformed lines silently

    return transactions


if __name__ == "__main__":
    path = sys.argv[1] if len(sys.argv) > 1 else "sample.pdf"
    try:
        txns = parse_pdf(path)
        print(f"Parsed {len(txns)} transaction(s):")
        for t in txns:
            print(f"  {t.date} | R${t.amount:.2f} | *{t.card_last4} | {t.transaction_number}")
    except PDFParseError as e:
        print(f"Error: {e}")
