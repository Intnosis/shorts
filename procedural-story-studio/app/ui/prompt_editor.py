"""Prompt entry and new project settings."""

from __future__ import annotations

from PySide6.QtCore import Signal
from PySide6.QtWidgets import (
    QComboBox,
    QFormLayout,
    QLabel,
    QLineEdit,
    QPlainTextEdit,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

EXAMPLE = ("Create a funny story about a poor blocky character who gets bullied at school, "
           "starts working hard, becomes rich, and surprises everyone.")


class PromptEditor(QWidget):
    requested = Signal(str, object, str)  # prompt, seed or None, orientation

    def __init__(self) -> None:
        super().__init__()
        self.prompt = QPlainTextEdit(EXAMPLE)
        self.seed = QLineEdit()
        self.seed.setPlaceholderText("leave empty to derive from the prompt")
        self.orientation = QComboBox()
        self.orientation.addItems(["vertical", "landscape"])
        button = QPushButton("Generate storyboard")
        button.clicked.connect(self._submit)
        self.message = QLabel(
            "English prompts. The story engine matches keywords to built-in plots "
            "(underdog, friendship, competition, mystery, adventure).")
        self.message.setWordWrap(True)
        form = QFormLayout()
        form.addRow("Format", self.orientation)
        form.addRow("Random seed", self.seed)
        layout = QVBoxLayout(self)
        layout.addWidget(QLabel("Describe your story"))
        layout.addWidget(self.prompt)
        layout.addLayout(form)
        layout.addWidget(self.message)
        layout.addWidget(button)

    def _submit(self) -> None:
        text = self.seed.text().strip()
        if text and not text.isdigit():
            self.message.setText("The seed must be a whole number.")
            return
        self.requested.emit(self.prompt.toPlainText(), int(text) if text else None,
                            self.orientation.currentText())
