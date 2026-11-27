"""Logging to console and a rotating file."""

import sys

from loguru import logger

from core.config import data_home


def setup_logging(verbose: bool = False) -> None:
    logger.remove()
    if sys.stderr is not None:  # None in windowed builds
        logger.add(sys.stderr, level="DEBUG" if verbose else "WARNING")
    logger.add(data_home() / "logs" / "studio.log", level="DEBUG", rotation="5 MB", retention=3)
