"""Run long tasks off the GUI thread."""

from __future__ import annotations

from collections.abc import Callable

from loguru import logger
from PySide6.QtCore import QThread, Signal

from core.event_bus import EventBus
from core.exceptions import StudioError
from core.task_manager import CancelToken


class Worker(QThread):
    progress = Signal(object)
    succeeded = Signal(object)
    failed = Signal(str)

    def __init__(self, task: Callable[[EventBus, CancelToken], object], parent=None) -> None:
        super().__init__(parent)
        self.task = task
        self.cancel = CancelToken()

    def run(self) -> None:
        events = EventBus()
        events.subscribe(self.progress.emit)
        try:
            self.succeeded.emit(self.task(events, self.cancel))
        except StudioError as error:
            self.failed.emit(str(error))
        except Exception as error:  # keep the window alive and log the details
            logger.exception("Background task failed")
            self.failed.emit(f"Unexpected error: {error}. See logs/studio.log.")
