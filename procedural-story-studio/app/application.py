"""Create the Qt application."""

from __future__ import annotations

import sys

from PySide6.QtWidgets import QApplication

from app.ui.main_window import MainWindow
from core.config import Settings
from core.constants import APP_TITLE
from core.logging_config import setup_logging
from engine.project_store import ProjectStore


def run() -> int:
    setup_logging()
    application = QApplication.instance() or QApplication(sys.argv)
    application.setApplicationName(APP_TITLE)
    window = MainWindow(ProjectStore(), Settings.load())
    window.show()
    return application.exec()
