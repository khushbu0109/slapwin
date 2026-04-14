from __future__ import annotations

import sys

from PyQt5.QtWidgets import QApplication, QMessageBox

from desktop_app.config import DesktopSettings
from desktop_app.ui.main_window import MainWindow


def main() -> int:
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)
    settings = DesktopSettings()
    try:
        window = MainWindow(settings)
        window.show()
    except Exception as exc:
        QMessageBox.critical(None, "SlapWin Startup Error", str(exc))
        return 1
    return app.exec_()


if __name__ == "__main__":
    raise SystemExit(main())
