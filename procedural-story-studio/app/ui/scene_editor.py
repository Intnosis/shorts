"""Storyboard: edit each scene's setting, camera and script."""

from __future__ import annotations

from PySide6.QtCore import Signal
from PySide6.QtWidgets import (
    QComboBox,
    QDoubleSpinBox,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from app.ui.preview_widget import PreviewWidget
from app.ui.timeline_editor import Timeline
from core.constants import LOCATIONS, SHOTS
from engine.models import Story


class SceneEditor(QWidget):
    changed = Signal()
    preview_requested = Signal(int)

    def __init__(self) -> None:
        super().__init__()
        self.story: Story | None = None
        self.list = QListWidget()
        self.list.setMaximumWidth(220)
        self.list.currentRowChanged.connect(self._show)
        self.location, self.shot, self.time = QComboBox(), QComboBox(), QComboBox()
        self.location.addItems(LOCATIONS)
        self.shot.addItems(SHOTS)
        self.time.addItems(["day", "evening", "night"])
        self.duration = QDoubleSpinBox()
        self.duration.setRange(2, 60)
        self.duration.setSuffix(" s minimum")
        self.form = QFormLayout()
        self.form.addRow("Location", self.location)
        self.form.addRow("Camera", self.shot)
        self.form.addRow("Time of day", self.time)
        self.form.addRow("Duration", self.duration)
        self.lines_form = QFormLayout()
        self.line_edits: list[QLineEdit] = []
        apply_button = QPushButton("Save scene changes")
        apply_button.clicked.connect(self._apply)
        preview_button = QPushButton("Preview scene")
        preview_button.clicked.connect(self._preview)
        self.error = QLabel()
        self.error.setWordWrap(True)
        editor = QVBoxLayout()
        editor.addLayout(self.form)
        editor.addWidget(QLabel("Script"))
        editor.addLayout(self.lines_form)
        editor.addWidget(apply_button)
        editor.addWidget(preview_button)
        editor.addWidget(self.error)
        editor.addStretch()
        self.preview = PreviewWidget()
        top = QHBoxLayout()
        top.addWidget(self.list)
        top.addLayout(editor, 2)
        top.addWidget(self.preview, 1)
        self.timeline = Timeline()
        self.timeline.selected.connect(self.list.setCurrentRow)
        layout = QVBoxLayout(self)
        layout.addLayout(top)
        layout.addWidget(self.timeline)

    def set_story(self, story: Story | None) -> None:
        self.story = story
        self.preview.clear_image()
        self.list.blockSignals(True)
        self.list.clear()
        if story:
            self.list.addItems([f"{i}. {s.title}" for i, s in enumerate(story.scenes, 1)])
        self.list.blockSignals(False)
        self.setEnabled(story is not None)
        if story:
            self.list.setCurrentRow(0)
            self._show(0)
        else:
            self.timeline.set_scenes([], 0)

    def _show(self, row: int) -> None:
        if not self.story or row < 0:
            return
        scene = self.story.scenes[row]
        self.location.setCurrentText(scene.location)
        self.shot.setCurrentText(scene.shot)
        self.time.setCurrentText(scene.time_of_day)
        self.duration.setValue(scene.duration)
        while self.lines_form.rowCount():
            self.lines_form.removeRow(0)
        self.line_edits = []
        for line in scene.dialogue:
            who = ("Narrator" if line.speaker_id == "narrator"
                   else self.story.character(line.speaker_id).name)
            edit = QLineEdit(line.text)
            edit.setMaxLength(300)
            self.lines_form.addRow(who, edit)
            self.line_edits.append(edit)
        self.error.clear()
        self.preview.clear_image()
        self.timeline.set_scenes(self.story.scenes, row)

    def _apply(self) -> bool:
        row = self.list.currentRow()
        if not self.story or row < 0:
            return False
        texts = [e.text().strip() for e in self.line_edits]
        if not all(texts):
            self.error.setText("Script lines cannot be empty.")
            return False
        scene = self.story.scenes[row]
        scene.location = self.location.currentText()
        scene.shot = self.shot.currentText()
        scene.time_of_day = self.time.currentText()
        scene.duration = self.duration.value()
        for line, text in zip(scene.dialogue, texts, strict=True):
            line.text = text
        self.timeline.set_scenes(self.story.scenes, row)
        self.error.setText("Saved.")
        self.changed.emit()
        return True

    def _preview(self) -> None:
        if self._apply():
            self.preview.clear_image("Rendering preview…")
            self.preview_requested.emit(self.list.currentRow())
