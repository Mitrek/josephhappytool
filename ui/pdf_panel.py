import os

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QDragEnterEvent, QDropEvent
from PyQt6.QtWidgets import (
    QLabel,
    QMessageBox,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from app.models import Transaction
from app.pdf_parser import PDFParseError, parse_pdf
from ui.styles import DROP_ZONE_STYLE, TABLE_STYLE


class _PdfDropZone(QLabel):
    file_dropped = pyqtSignal(str)

    def __init__(self):
        super().__init__("Drop Visa Settlement PDF here")
        self.setAcceptDrops(True)
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setMinimumHeight(90)
        self.setStyleSheet(DROP_ZONE_STYLE)

    def dragEnterEvent(self, event: QDragEnterEvent):
        if event.mimeData().hasUrls():
            paths = [u.toLocalFile() for u in event.mimeData().urls()]
            if len(paths) == 1 and paths[0].lower().endswith(".pdf"):
                event.acceptProposedAction()
                return
        event.ignore()

    def dropEvent(self, event: QDropEvent):
        for url in event.mimeData().urls():
            path = url.toLocalFile()
            if path.lower().endswith(".pdf"):
                self.file_dropped.emit(path)
                break


class PdfPanel(QWidget):
    transactions_loaded = pyqtSignal(list)  # list[Transaction]

    def __init__(self):
        super().__init__()
        self.transactions: list[Transaction] = []

        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(8)

        title = QLabel("Visa Settlement PDF")
        title.setObjectName("panelTitle")
        layout.addWidget(title)

        self._drop_zone = _PdfDropZone()
        self._drop_zone.file_dropped.connect(self._on_file_dropped)
        layout.addWidget(self._drop_zone)

        self._table = QTableWidget(0, 4)
        self._table.setHorizontalHeaderLabels(["Amount (R$)", "Date", "Card Last 4", "Txn Number"])
        self._table.horizontalHeader().setStretchLastSection(True)
        self._table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self._table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self._table.setStyleSheet(TABLE_STYLE)
        layout.addWidget(self._table)

    def _on_file_dropped(self, path: str):
        try:
            transactions = parse_pdf(path)
        except PDFParseError as e:
            QMessageBox.critical(self, "PDF Error", str(e))
            return

        if not transactions:
            QMessageBox.warning(
                self,
                "No Transactions Found",
                "No transactions could be parsed from this PDF.\n"
                "Please check that it is the correct Visa settlement file.",
            )
            return

        self.transactions = transactions
        filename = os.path.basename(path)
        self._drop_zone.setText(f"✓  {filename}  ({len(transactions)} transactions)")
        self._populate_table(transactions)
        self.transactions_loaded.emit(transactions)

    def _populate_table(self, transactions: list[Transaction]):
        self._table.setRowCount(0)
        for txn in transactions:
            row = self._table.rowCount()
            self._table.insertRow(row)

            amount_item = QTableWidgetItem(f"{txn.amount:.2f}")
            amount_item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            self._table.setItem(row, 0, amount_item)
            self._table.setItem(row, 1, QTableWidgetItem(txn.date))
            self._table.setItem(row, 2, QTableWidgetItem(txn.card_last4))
            self._table.setItem(row, 3, QTableWidgetItem(txn.transaction_number))
