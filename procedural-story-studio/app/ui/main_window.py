"""Main window: connects the panels to the engine."""

from __future__ import annotations

from pathlib import Path

from PySide6.QtWidgets import QMainWindow, QMessageBox, QTabWidget

from app.ui.character_editor import CharacterEditor
from app.ui.dashboard import Dashboard
from app.ui.export_dialog import ExportPanel
from app.ui.prompt_editor import PromptEditor
from app.ui.scene_editor import SceneEditor
from app.ui.settings_dialog import SettingsPanel
from app.ui.workers import Worker
from core.config import Settings
from core.constants import APP_TITLE
from core.exceptions import StudioError
from engine.models import Story
from engine.project_store import ProjectStore
from engine.rendering.export_manager import export_video, preview_still
from engine.story.story_generator import generate_story


class MainWindow(QMainWindow):
    def __init__(self, store: ProjectStore, settings: Settings) -> None:
        super().__init__()
        self.store, self.settings = store, settings
        self.project: str | None = None
        self.story: Story | None = None
        self.worker: Worker | None = None
        self.setWindowTitle(APP_TITLE)
        self.resize(1000, 700)

        self.dashboard = Dashboard(store)
        self.prompt = PromptEditor()
        self.scenes = SceneEditor()
        self.characters = CharacterEditor()
        self.export = ExportPanel()
        self.tabs = QTabWidget()
        for widget, title in (
            (self.dashboard, "Projects"), (self.prompt, "New project"),
            (self.scenes, "Storyboard"), (self.characters, "Characters"),
            (self.export, "Audio && export"), (SettingsPanel(settings), "Settings"),
        ):
            self.tabs.addTab(widget, title)
        self.setCentralWidget(self.tabs)

        self.dashboard.opened.connect(self.open_project)
        self.dashboard.deleted.connect(self._deleted)
        self.prompt.requested.connect(self.create_project)
        self.scenes.changed.connect(self.save)
        self.scenes.preview_requested.connect(self.preview)
        self.characters.changed.connect(self.save)
        self.export.changed.connect(self.save)
        self.export.start_requested.connect(self.render)
        self.export.cancel_requested.connect(self._cancel)
        self._load(None, None)

    def _error(self, message: str) -> None:
        QMessageBox.warning(self, APP_TITLE, message)

    def _busy(self) -> bool:
        return self.worker is not None and self.worker.isRunning()

    def _load(self, project: str | None, story: Story | None) -> None:
        self.project, self.story = project, story
        video = None
        if project:
            row = next((r for r in self.store.list() if r["id"] == project), None)
            video = Path(row["last_video"]) if row and row["last_video"] else None
        self.scenes.set_story(story)
        self.characters.set_story(story)
        self.export.set_story(story, video)

    def create_project(self, prompt: str, seed: int | None, orientation: str) -> None:
        if self._busy():
            return self._error("Wait for the current task to finish or cancel it.")
        try:
            story = generate_story(prompt, seed)
            story.output.orientation = orientation
            project = self.store.create(story)
        except (StudioError, OSError) as error:
            return self._error(str(error))
        self.dashboard.refresh()
        self._load(project, story)
        self.tabs.setCurrentWidget(self.scenes)
        if story.warnings:
            QMessageBox.information(self, APP_TITLE, "\n".join(story.warnings))

    def open_project(self, project: str) -> None:
        if self._busy():
            return self._error("Wait for the current task to finish or cancel it.")
        try:
            story = self.store.load(project)
        except StudioError as error:
            return self._error(str(error))
        self._load(project, story)
        self.tabs.setCurrentWidget(self.scenes)

    def _deleted(self, project: str) -> None:
        if project == self.project:
            self._load(None, None)

    def save(self) -> None:
        if self.project and self.story:
            try:
                self.store.save(self.project, self.story)
            except (StudioError, OSError, ValueError) as error:
                self._error(f"Could not save: {error}")

    def _start(self, task, succeeded) -> None:
        self.worker = Worker(task, self)
        self.worker.progress.connect(self.export.show_progress)
        self.worker.succeeded.connect(succeeded)
        self.worker.failed.connect(self._failed)
        self.worker.finished.connect(lambda: self.export.set_busy(False))
        self.export.set_busy(True)
        self.worker.start()

    def _failed(self, message: str) -> None:
        self.export.status.setText(message)
        self.scenes.preview.clear_image("Preview failed.")
        self._error(message)

    def render(self, quality: str) -> None:
        if self._busy() or not self.story or not self.project:
            return
        project, story = self.project, self.story.model_copy(deep=True)
        folder = self.store.folder(project)
        target = folder / "output" / f"{story.story_id}_{quality}.mp4"
        if target.exists():
            answer = QMessageBox.question(self, APP_TITLE, f"Replace {target.name}?")
            if answer != QMessageBox.StandardButton.Yes:
                return
        settings = self.settings.model_copy()

        def task(events, cancel):
            return export_video(story, folder, settings, quality, target, events, cancel,
                                overwrite=True)

        def done(video):
            self.store.set_video(project, video)
            if project == self.project:
                self.export.set_video(video)

        self._start(task, done)

    def preview(self, scene_index: int) -> None:
        if self._busy() or not self.story or not self.project:
            return self.scenes.preview.clear_image("Busy: try again when the task finishes.")
        project, story = self.project, self.story.model_copy(deep=True)
        folder, settings = self.store.folder(project), self.settings.model_copy()

        def done(image):
            if project == self.project and self.scenes.list.currentRow() == scene_index:
                self.scenes.preview.show_image(image)
            self.export.status.setText("Preview ready.")

        self._start(lambda events, cancel: preview_still(
            story, scene_index, folder, settings, cancel), done)

    def _cancel(self) -> None:
        if self.worker:
            self.worker.cancel.cancel()
            self.export.status.setText("Cancelling…")

    def closeEvent(self, event) -> None:  # noqa: N802
        if self._busy():
            answer = QMessageBox.question(
                self, APP_TITLE, "A task is running. Stop it and quit? Finished frames are kept.")
            if answer != QMessageBox.StandardButton.Yes:
                return event.ignore()
            self.worker.cancel.cancel()
            self.worker.wait(15000)
        event.accept()
