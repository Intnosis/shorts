"""Audio options, export settings and render progress."""

from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import QUrl, Signal
from PySide6.QtGui import QDesktopServices
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QProgressBar,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from core.event_bus import Progress
from engine.models import Story

OPTIONS = (("voice", "Voice narration"), ("music", "Background music"),
           ("sound_effects", "Sound effects"), ("subtitles", "Burned-in subtitles"))


class ExportPanel(QWidget):
    start_requested = Signal(str)
    cancel_requested = Signal()
    changed = Signal()

    def __init__(self) -> None:
        super().__init__()
        self.story: Story | None = None
        self.video: Path | None = None
        self.quality = QComboBox()
        self.quality.addItem("Draft - 360p, quick check", "draft")
        self.quality.addItem("Preview - 720p", "preview")
        self.quality.addItem("Final - 1080p", "final")
        self.orientation = QComboBox()
        self.orientation.addItems(["vertical", "landscape"])
        self.orientation.currentTextChanged.connect(self._update_story)
        form = QFormLayout()
        form.addRow("Quality", self.quality)
        form.addRow("Format", self.orientation)
        self.checks = {}
        for field, label in OPTIONS:
            box = QCheckBox(label)
            box.toggled.connect(self._update_story)
            self.checks[field] = box
            form.addRow(box)
        self.start = QPushButton("Render video")
        self.start.clicked.connect(
            lambda: self.start_requested.emit(self.quality.currentData()))
        self.cancel = QPushButton("Cancel")
        self.cancel.setEnabled(False)
        self.cancel.clicked.connect(self.cancel_requested)
        self.open = QPushButton("Open video")
        self.open.setEnabled(False)
        self.open.clicked.connect(
            lambda: QDesktopServices.openUrl(QUrl.fromLocalFile(str(self.video))))
        buttons = QHBoxLayout()
        for button in (self.start, self.cancel, self.open):
            buttons.addWidget(button)
        self.bar = QProgressBar()
        self.bar.setRange(0, 1000)
        self.status = QLabel("Ready.")
        self.status.setWordWrap(True)
        layout = QVBoxLayout(self)
        layout.addLayout(form)
        layout.addLayout(buttons)
        layout.addWidget(self.bar)
        layout.addWidget(self.status)
        layout.addStretch()

    def set_story(self, story: Story | None, video: Path | None = None) -> None:
        self.story = None  # avoid saving while the widgets are being filled
        if story:
            self.orientation.setCurrentText(story.output.orientation)
            for field, box in self.checks.items():
                box.setChecked(getattr(story.output, field))
        self.story = story
        self.set_video(video)
        self.bar.setValue(0)
        self.status.setText("Ready." if story else "Open or create a project first.")
        self.setEnabled(story is not None)

    def set_video(self, video: Path | None) -> None:
        self.video = video if video and video.is_file() else None
        self.open.setEnabled(self.video is not None)

    def _update_story(self, *_) -> None:
        if not self.story:
            return
        self.story.output.orientation = self.orientation.currentText()
        for field, box in self.checks.items():
            setattr(self.story.output, field, box.isChecked())
        self.changed.emit()

    def set_busy(self, busy: bool) -> None:
        self.start.setEnabled(not busy)
        self.cancel.setEnabled(busy)
        self.quality.setEnabled(not busy)
        self.orientation.setEnabled(not busy)
        for box in self.checks.values():
            box.setEnabled(not busy)

    def show_progress(self, event: Progress) -> None:
        self.bar.setValue(round(event.fraction * 1000))
        eta = ""
        if event.eta_seconds:
            eta = f"  About {max(1, round(event.eta_seconds / 60))} min of rendering left."
        self.status.setText(f"[{event.stage}] {event.message}{eta}")
