"""Cancellation support and safe external process execution."""

from __future__ import annotations

import os
import subprocess
import sys
import tempfile
import threading
import time
from collections.abc import Callable

from loguru import logger

from core.exceptions import CancelledError


class CancelToken:
    def __init__(self) -> None:
        self._event = threading.Event()

    def cancel(self) -> None:
        self._event.set()

    @property
    def cancelled(self) -> bool:
        return self._event.is_set()

    def check(self) -> None:
        if self.cancelled:
            raise CancelledError(
                "Cancelled. Finished work is kept; run the render again to resume.")


def external_env() -> dict[str, str]:
    """Environment for external programs.

    A packaged (PyInstaller) app changes LD_LIBRARY_PATH, which can break Blender
    and FFmpeg, so the original value is restored for them.
    """
    env = dict(os.environ)
    if getattr(sys, "frozen", False) and sys.platform.startswith("linux"):
        original = env.pop("LD_LIBRARY_PATH_ORIG", None)
        env.pop("LD_LIBRARY_PATH", None)
        if original:
            env["LD_LIBRARY_PATH"] = original
    return env


def run_process(
    command: list[str],
    cancel: CancelToken | None = None,
    on_poll: Callable[[], None] | None = None,
    timeout: float | None = None,
) -> tuple[int, str]:
    """Run a command without a shell. Return (exit code, combined output)."""
    logger.debug("Running: {}", command)
    cancel = cancel or CancelToken()
    started = time.monotonic()
    with tempfile.TemporaryFile() as log:
        process = subprocess.Popen(command, stdout=log, stderr=subprocess.STDOUT,
                                   env=external_env())
        try:
            while process.poll() is None:
                cancel.check()
                if on_poll:
                    on_poll()
                if timeout and time.monotonic() - started > timeout:
                    raise TimeoutError(f"{command[0]} exceeded {timeout:.0f} seconds")
                time.sleep(0.2)
        finally:
            if process.poll() is None:
                process.kill()
                process.wait()
        log.seek(0)
        return process.returncode, log.read().decode("utf-8", errors="replace")
