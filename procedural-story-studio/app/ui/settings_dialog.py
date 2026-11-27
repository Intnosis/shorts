"""Tool paths, engines and the dependency report."""

from __future__ import annotations

from PySide6.QtWidgets import (
    QComboBox,
    QFileDialog,
    QFormLayout,
    QHBoxLayout,
    QLineEdit,
    QPlainTextEdit,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from core.config import Settings
from engine import diagnostics

PATH_FIELDS = (("blender_path", "Blender program", False), ("ffmpeg_path", "FFmpeg", False),
               ("ffprobe_path", "FFprobe", False),
               ("piper_voices_dir", "Piper voices folder", True))


class SettingsPanel(QWidget):
    def __init__(self, settings: Settings) -> None:
        super().__init__()
        self.settings = settings
        form = QFormLayout()
        self.paths = {}
        for field, label, folder in PATH_FIELDS:
            edit = QLineEdit(getattr(settings, field))
            edit.setPlaceholderText("find automatically")
            browse = QPushButton("Browse…")
            browse.clicked.connect(lambda _=False, e=edit, f=folder: self._browse(e, f))
            row = QHBoxLayout()
            row.addWidget(edit)
            row.addWidget(browse)
            form.addRow(label, row)
            self.paths[field] = edit
        self.engine = QComboBox()
        self.engine.addItems(["eevee", "cycles", "workbench"])
        self.engine.setCurrentText(settings.render_engine)
        self.tts = QComboBox()
        self.tts.addItems(["auto", "piper", "espeak", "silent"])
        self.tts.setCurrentText(settings.tts_engine)
        form.addRow("Render engine", self.engine)
        form.addRow("Speech engine", self.tts)
        save = QPushButton("Save settings and check dependencies")
        save.clicked.connect(self._save)
        self.report = QPlainTextEdit()
        self.report.setReadOnly(True)
        layout = QVBoxLayout(self)
        layout.addLayout(form)
        layout.addWidget(save)
        layout.addWidget(self.report)

    def _browse(self, edit: QLineEdit, folder: bool) -> None:
        if folder:
            path = QFileDialog.getExistingDirectory(self, "Choose folder")
        else:
            path = QFileDialog.getOpenFileName(self, "Choose program")[0]
        if path:
            edit.setText(path)

    def _save(self) -> None:
        for field, edit in self.paths.items():
            setattr(self.settings, field, edit.text().strip())
        self.settings.render_engine = self.engine.currentText()
        self.settings.tts_engine = self.tts.currentText()
        self.settings.save()
        self.report.setPlainText(
            diagnostics.format_report(diagnostics.run_checks(self.settings)))
