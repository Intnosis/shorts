"""A proportional timeline of scenes; click a block to select that scene."""

from __future__ import annotations

from PySide6.QtCore import QRectF, Qt, Signal
from PySide6.QtGui import QColor, QPainter
from PySide6.QtWidgets import QWidget

COLORS = ("#3d6ea8", "#8a5a9e", "#3f8a6b", "#b0703a", "#a84a55", "#5b6b8c")


class Timeline(QWidget):
    selected = Signal(int)

    def __init__(self) -> None:
        super().__init__()
        self.scenes: list = []
        self.current = 0
        self.setMinimumHeight(48)

    def set_scenes(self, scenes: list, current: int) -> None:
        self.scenes, self.current = scenes, current
        self.update()

    def _blocks(self) -> list[QRectF]:
        total = sum(s.duration for s in self.scenes) or 1
        x, blocks = 0.0, []
        for scene in self.scenes:
            width = self.width() * scene.duration / total
            blocks.append(QRectF(x + 1, 2, width - 2, self.height() - 4))
            x += width
        return blocks

    def paintEvent(self, event) -> None:  # noqa: N802 (Qt name)
        painter = QPainter(self)
        for index, (scene, block) in enumerate(zip(self.scenes, self._blocks(), strict=True)):
            color = QColor(COLORS[index % len(COLORS)])
            painter.fillRect(block, color.lighter(135) if index == self.current else color)
            painter.setPen(QColor("white"))
            painter.drawText(block, Qt.AlignmentFlag.AlignCenter,
                             f"{index + 1}. {scene.duration:.0f}s")

    def mousePressEvent(self, event) -> None:  # noqa: N802
        for index, block in enumerate(self._blocks()):
            if block.contains(event.position()):
                self.selected.emit(index)
