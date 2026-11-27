"""Minimal publish/subscribe used to report progress without depending on the UI."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass


@dataclass(frozen=True)
class Progress:
    stage: str
    message: str
    fraction: float  # overall progress, 0..1
    eta_seconds: float | None = None


class EventBus:
    def __init__(self) -> None:
        self._subscribers: list[Callable[[Progress], None]] = []

    def subscribe(self, callback: Callable[[Progress], None]) -> None:
        self._subscribers.append(callback)

    def publish(self, event: Progress) -> None:
        for callback in self._subscribers:
            callback(event)
