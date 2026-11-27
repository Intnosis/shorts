"""Shows a rendered preview frame, scaled to fit."""

from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import QSize, Qt
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import QLabel


class PreviewWidget(QLabel):
    def __init__(self) -> None:
        super().__init__("Select 'Preview scene' to render a frame.")
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setMinimumSize(280, 320)
        self.setWordWrap(True)
        self._source: QPixmap | None = None

    def show_image(self, path: Path) -> None:
        self._source = QPixmap(str(path))
        self._rescale()

    def clear_image(self, text: str = "No preview yet.") -> None:
        self._source = None
        self.setText(text)

    def sizeHint(self) -> QSize:  # noqa: N802
        return QSize(320, 460)

    def resizeEvent(self, event) -> None:  # noqa: N802
        super().resizeEvent(event)
        self._rescale()

    def _rescale(self) -> None:
        if self._source:
            self.setPixmap(self._source.scaled(
                self.size(), Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation))
