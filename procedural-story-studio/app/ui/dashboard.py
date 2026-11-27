"""Project history."""

from __future__ import annotations

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QMessageBox,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from engine.project_store import ProjectStore


class Dashboard(QWidget):
    opened = Signal(str)
    deleted = Signal(str)

    def __init__(self, store: ProjectStore) -> None:
        super().__init__()
        self.store = store
        self.list = QListWidget()
        self.list.itemDoubleClicked.connect(lambda _: self._open())
        open_button, delete_button = QPushButton("Open project"), QPushButton("Delete…")
        open_button.clicked.connect(self._open)
        delete_button.clicked.connect(self._delete)
        buttons = QHBoxLayout()
        buttons.addWidget(open_button)
        buttons.addWidget(delete_button)
        buttons.addStretch()
        layout = QVBoxLayout(self)
        layout.addWidget(QLabel("Your projects (newest first)"))
        layout.addWidget(self.list)
        layout.addLayout(buttons)
        self.refresh()

    def refresh(self) -> None:
        self.list.clear()
        for row in self.store.list():
            item = QListWidgetItem(f"{row['title']}   ({row['updated'][:10]})\n{row['prompt']}")
            item.setData(Qt.ItemDataRole.UserRole, row["id"])
            self.list.addItem(item)

    def _selected(self) -> str | None:
        item = self.list.currentItem()
        return item.data(Qt.ItemDataRole.UserRole) if item else None

    def _open(self) -> None:
        if project := self._selected():
            self.opened.emit(project)

    def _delete(self) -> None:
        project = self._selected()
        if not project:
            return
        answer = QMessageBox.question(
            self, "Delete project", "Permanently delete this project and its videos?")
        if answer == QMessageBox.StandardButton.Yes:
            self.store.delete(project)
            self.deleted.emit(project)
            self.refresh()
