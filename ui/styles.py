PENDING_COLOR = "#F5C518"
VERIFIED_COLOR = "#28A745"
NOT_FOUND_COLOR = "#DC3545"

DROP_ZONE_STYLE = """
    QLabel {
        border: 2px dashed #888888;
        border-radius: 8px;
        color: #888888;
        font-size: 14px;
        padding: 20px;
        background-color: #1e1e1e;
    }
    QLabel:hover {
        border-color: #aaaaaa;
        color: #aaaaaa;
    }
"""

TABLE_STYLE = """
    QTableWidget {
        background-color: #1e1e1e;
        color: #dddddd;
        gridline-color: #333333;
        border: none;
        font-size: 12px;
    }
    QHeaderView::section {
        background-color: #2a2a2a;
        color: #aaaaaa;
        padding: 4px;
        border: none;
        font-weight: bold;
    }
    QTableWidget::item:selected {
        background-color: #3a3a3a;
    }
"""

LIST_STYLE = """
    QListWidget {
        background-color: #1e1e1e;
        color: #dddddd;
        border: none;
        font-size: 12px;
    }
    QListWidget::item {
        padding: 6px 8px;
        border-bottom: 1px solid #2a2a2a;
    }
    QListWidget::item:selected {
        background-color: #3a3a3a;
    }
"""

WINDOW_STYLE = """
    QMainWindow, QWidget {
        background-color: #141414;
        color: #dddddd;
    }
    QPushButton#runBtn {
        background-color: #0057b7;
        color: white;
        border: none;
        border-radius: 6px;
        font-size: 14px;
        font-weight: bold;
        padding: 8px 32px;
    }
    QPushButton#runBtn:hover {
        background-color: #0069d9;
    }
    QPushButton#runBtn:disabled {
        background-color: #333333;
        color: #666666;
    }
    QLabel#counter {
        font-size: 14px;
        color: #aaaaaa;
    }
    QLabel#panelTitle {
        font-size: 13px;
        font-weight: bold;
        color: #888888;
        padding: 4px 0;
    }
    QSplitter::handle {
        background-color: #2a2a2a;
        width: 2px;
    }
"""
