"""Edit names, colours, hair and voices. Changes apply to every scene."""

from __future__ import annotations

from PySide6.QtCore import Signal
from PySide6.QtGui import QColor
from PySide6.QtWidgets import (
    QColorDialog,
    QComboBox,
    QFormLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QSpinBox,
    QVBoxLayout,
    QWidget,
)

from engine.models import Story

PARTS = ("skin", "hair", "shirt", "pants", "shoes")


class CharacterEditor(QWidget):
    changed = Signal()

    def __init__(self) -> None:
        super().__init__()
        self.story: Story | None = None
        self.colors: dict[str, tuple] = {}
        self.choose = QComboBox()
        self.choose.currentIndexChanged.connect(self._show)
        self.name = QLineEdit()
        self.name.setMaxLength(30)
        self.hair_style, self.accessory = QComboBox(), QComboBox()
        self.hair_style.addItems(["flat", "spiky", "long", "cap", "bun"])
        self.accessory.addItems(["none", "glasses", "backpack", "tie", "bow"])
        self.pitch, self.speed = QSpinBox(), QSpinBox()
        self.pitch.setRange(0, 99)
        self.speed.setRange(80, 300)
        self.piper_model = QLineEdit()
        self.piper_model.setPlaceholderText("optional file name, e.g. en_US-voice-medium.onnx")
        form = QFormLayout()
        form.addRow("Character", self.choose)
        form.addRow("Name", self.name)
        self.buttons = {}
        for part in PARTS:
            button = QPushButton()
            button.clicked.connect(lambda _=False, p=part: self._pick(p))
            self.buttons[part] = button
            form.addRow(f"{part.title()} colour", button)
        form.addRow("Hair style", self.hair_style)
        form.addRow("Accessory", self.accessory)
        form.addRow("eSpeak pitch", self.pitch)
        form.addRow("eSpeak speed", self.speed)
        form.addRow("Piper voice", self.piper_model)
        save = QPushButton("Save character")
        save.clicked.connect(self._apply)
        self.note = QLabel("Renaming does not rewrite the name inside existing script lines.")
        layout = QVBoxLayout(self)
        layout.addLayout(form)
        layout.addWidget(save)
        layout.addWidget(self.note)
        layout.addStretch()

    def set_story(self, story: Story | None) -> None:
        self.story = story
        self.choose.blockSignals(True)
        self.choose.clear()
        if story:
            self.choose.addItems([f"{c.name} ({c.role})" for c in story.characters])
        self.choose.blockSignals(False)
        self.setEnabled(story is not None)
        self._show(0)

    def _show(self, index: int) -> None:
        if not self.story or index < 0:
            return
        character = self.story.characters[index]
        self.name.setText(character.name)
        for part in PARTS:
            self._set_color(part, getattr(character.appearance, part))
        self.hair_style.setCurrentText(character.appearance.hair_style)
        self.accessory.setCurrentText(character.appearance.accessory)
        self.pitch.setValue(character.voice.pitch)
        self.speed.setValue(character.voice.speed)
        self.piper_model.setText(character.voice.piper_model)

    def _set_color(self, part: str, color: tuple) -> None:
        self.colors[part] = tuple(color)
        shown = QColor.fromRgbF(*color)
        self.buttons[part].setStyleSheet(f"background-color: {shown.name()};")

    def _pick(self, part: str) -> None:
        chosen = QColorDialog.getColor(QColor.fromRgbF(*self.colors[part]), self)
        if chosen.isValid():
            self._set_color(part, (chosen.redF(), chosen.greenF(), chosen.blueF()))

    def _apply(self) -> None:
        index = self.choose.currentIndex()
        if not self.story or index < 0 or not self.name.text().strip():
            return
        character = self.story.characters[index]
        character.name = self.name.text().strip()
        for part in PARTS:
            setattr(character.appearance, part, self.colors[part])
        character.appearance.hair_style = self.hair_style.currentText()
        character.appearance.accessory = self.accessory.currentText()
        character.voice.pitch = self.pitch.value()
        character.voice.speed = self.speed.value()
        character.voice.piper_model = self.piper_model.text().strip()
        self.choose.setItemText(index, f"{character.name} ({character.role})")
        self.changed.emit()
