import os

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QColor, QDragEnterEvent, QDropEvent
from PyQt6.QtWidgets import (
    QLabel,
    QListWidget,
    QListWidgetItem,
    QVBoxLayout,
    QWidget,
)

from app.models import Receipt, ReceiptStatus
from ui.styles import DROP_ZONE_STYLE, LIST_STYLE, NOT_FOUND_COLOR, PENDING_COLOR, VERIFIED_COLOR


class _PngDropZone(QLabel):
    files_dropped = pyqtSignal(list)  # list[str]

    def __init__(self):
        super().__init__("Drop Receipt PNGs here\n(multiple files accepted)")
        self.setAcceptDrops(True)
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setMinimumHeight(90)
        self.setStyleSheet(DROP_ZONE_STYLE)

    def dragEnterEvent(self, event: QDragEnterEvent):
        if event.mimeData().hasUrls():
            paths = [u.toLocalFile() for u in event.mimeData().urls()]
            if all(p.lower().endswith(".png") for p in paths):
                event.acceptProposedAction()
                return
        event.ignore()

    def dropEvent(self, event: QDropEvent):
        paths = [
            u.toLocalFile()
            for u in event.mimeData().urls()
            if u.toLocalFile().lower().endswith(".png")
        ]
        if paths:
            self.files_dropped.emit(paths)


_STATUS_ICONS = {
    ReceiptStatus.PENDING: "🟡",
    ReceiptStatus.VERIFIED: "✅",
    ReceiptStatus.NOT_FOUND: "❌",
}

_STATUS_COLORS = {
    ReceiptStatus.PENDING: PENDING_COLOR,
    ReceiptStatus.VERIFIED: VERIFIED_COLOR,
    ReceiptStatus.NOT_FOUND: NOT_FOUND_COLOR,
}


class ReceiptPanel(QWidget):
    def __init__(self):
        super().__init__()
        self.receipts: list[Receipt] = []
        self._items: list[QListWidgetItem] = []

        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(8)

        title = QLabel("Receipt Photos")
        title.setObjectName("panelTitle")
        layout.addWidget(title)

        self._drop_zone = _PngDropZone()
        self._drop_zone.files_dropped.connect(self._on_files_dropped)
        layout.addWidget(self._drop_zone)

        self._list = QListWidget()
        self._list.setStyleSheet(LIST_STYLE)
        layout.addWidget(self._list)

    def _on_files_dropped(self, paths: list[str]):
        for path in paths:
            receipt = Receipt(file_path=path)
            self.receipts.append(receipt)
            self._add_list_item(receipt)

    def _add_list_item(self, receipt: Receipt):
        filename = os.path.basename(receipt.file_path)
        icon = _STATUS_ICONS[receipt.status]
        item = QListWidgetItem(f"{icon}  {filename}")
        item.setForeground(QColor(_STATUS_COLORS[receipt.status]))
        self._list.addItem(item)
        self._items.append(item)

    def update_receipt(self, index: int, receipt: Receipt):
        if index >= len(self._items):
            return
        filename = os.path.basename(receipt.file_path)
        icon = _STATUS_ICONS[receipt.status]
        label = f"{icon}  {filename}"
        if receipt.error_message:
            label += f"  — {receipt.error_message}"
        self._items[index].setText(label)
        self._items[index].setForeground(QColor(_STATUS_COLORS[receipt.status]))

    def clear_receipts(self):
        self.receipts.clear()
        self._items.clear()
        self._list.clear()
