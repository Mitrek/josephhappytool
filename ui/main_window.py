from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QSplitter,
    QVBoxLayout,
    QWidget,
)

from app.models import Receipt, ReceiptStatus
from app.worker import OcrWorker
from ui.pdf_panel import PdfPanel
from ui.receipt_panel import ReceiptPanel
from ui.styles import WINDOW_STYLE


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Joseph Happy Tool")
        self.setStyleSheet(WINDOW_STYLE)

        self._worker: OcrWorker | None = None

        central = QWidget()
        self.setCentralWidget(central)
        root = QVBoxLayout(central)
        root.setContentsMargins(12, 12, 12, 12)
        root.setSpacing(10)

        splitter = QSplitter(Qt.Orientation.Horizontal)

        self._pdf_panel = PdfPanel()
        self._pdf_panel.transactions_loaded.connect(self._on_transactions_loaded)
        splitter.addWidget(self._pdf_panel)

        self._receipt_panel = ReceiptPanel()
        splitter.addWidget(self._receipt_panel)

        splitter.setSizes([500, 500])
        root.addWidget(splitter, stretch=1)

        bottom = QHBoxLayout()
        bottom.setContentsMargins(0, 4, 0, 0)

        self._run_btn = QPushButton("Run")
        self._run_btn.setObjectName("runBtn")
        self._run_btn.setFixedHeight(40)
        self._run_btn.clicked.connect(self._on_run_clicked)
        bottom.addWidget(self._run_btn)

        bottom.addStretch()

        self._counter = QLabel("Verified: 0 / 0")
        self._counter.setObjectName("counter")
        bottom.addWidget(self._counter)

        root.addLayout(bottom)

    def _on_transactions_loaded(self, transactions):
        self._update_counter()

    def _on_run_clicked(self):
        if not self._pdf_panel.transactions:
            QMessageBox.warning(self, "No PDF", "Please drop a Visa settlement PDF first.")
            return

        receipts = self._receipt_panel.receipts
        if not receipts:
            QMessageBox.warning(self, "No Receipts", "Please drop at least one receipt PNG.")
            return

        pending = [r for r in receipts if r.status == ReceiptStatus.PENDING]
        if not pending:
            QMessageBox.information(self, "Nothing to Process", "All receipts have already been processed.")
            return

        self._run_btn.setEnabled(False)

        self._worker = OcrWorker(pending, self._pdf_panel.transactions)
        self._worker.receipt_updated.connect(self._on_receipt_updated)
        self._worker.all_done.connect(self._on_all_done)
        self._worker.start()

    def _on_receipt_updated(self, _pending_index: int, receipt: Receipt):
        receipts = self._receipt_panel.receipts
        try:
            global_index = receipts.index(receipt)
        except ValueError:
            return
        self._receipt_panel.update_receipt(global_index, receipt)
        self._update_counter()

    def _on_all_done(self):
        self._run_btn.setEnabled(True)
        self._worker = None

    def _update_counter(self):
        receipts = self._receipt_panel.receipts
        verified = sum(1 for r in receipts if r.status == ReceiptStatus.VERIFIED)
        total = len(receipts)
        self._counter.setText(f"Verified: {verified} / {total}")
