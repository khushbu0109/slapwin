from __future__ import annotations

from PyQt5.QtWidgets import QAction, QMenu, QSystemTrayIcon


class SlapWinTray(QSystemTrayIcon):
    def __init__(self, icon, parent=None) -> None:
        super().__init__(icon, parent)
        self.menu = QMenu()
        self.show_action = QAction("Open SlapWin", self)
        self.toggle_action = QAction("Pause Listening", self)
        self.quit_action = QAction("Exit", self)
        self.menu.addAction(self.show_action)
        self.menu.addAction(self.toggle_action)
        self.menu.addSeparator()
        self.menu.addAction(self.quit_action)
        self.setContextMenu(self.menu)
