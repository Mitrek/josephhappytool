from PyQt6.QtCore import QThread, pyqtSignal

from app.matcher import find_match
from app.models import Receipt, ReceiptStatus, Transaction
from app.ocr_client import OCRError, extract_receipt_fields


class OcrWorker(QThread):
    receipt_updated = pyqtSignal(int, object)  # (index, Receipt)
    all_done = pyqtSignal()

    def __init__(self, receipts: list[Receipt], transactions: list[Transaction]):
        super().__init__()
        self.receipts = receipts
        self.transactions = transactions

    def run(self):
        for i, receipt in enumerate(self.receipts):
            try:
                extracted = extract_receipt_fields(receipt.file_path)
                receipt.extracted = extracted
                match = find_match(extracted, self.transactions)
                if match:
                    receipt.status = ReceiptStatus.VERIFIED
                    receipt.matched_transaction = match
                else:
                    receipt.status = ReceiptStatus.NOT_FOUND
            except OCRError as e:
                receipt.status = ReceiptStatus.NOT_FOUND
                receipt.error_message = str(e)

            self.receipt_updated.emit(i, receipt)

        self.all_done.emit()
