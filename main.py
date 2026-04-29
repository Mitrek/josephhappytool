import os
import sys

from dotenv import load_dotenv

load_dotenv()

from PyQt6.QtWidgets import QApplication, QMessageBox


def _check_env():
    if not os.environ.get("OPENAI_API_KEY"):
        app = QApplication(sys.argv)
        QMessageBox.critical(
            None,
            "Missing API Key",
            "OPENAI_API_KEY environment variable is not set.\n\n"
            "Create a .env file with:\n  OPENAI_API_KEY=your_key_here\n\n"
            "Then restart the application.",
        )
        sys.exit(1)


if __name__ == "__main__":
    _check_env()

    from ui.main_window import MainWindow

    app = QApplication(sys.argv)
    app.setApplicationName("Joseph Happy Tool")

    window = MainWindow()
    window.resize(1100, 700)
    window.show()

    sys.exit(app.exec())
