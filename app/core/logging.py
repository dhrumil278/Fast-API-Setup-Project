"""Logging configuration."""
import logging
import sys
from typing import Any

from app.core.config import get_settings


def setup_logging(level: str | None = None) -> None:
    """Configure application logging."""
    settings = get_settings()
    log_level = level or ("DEBUG" if settings.DEBUG else "INFO")

    logging.basicConfig(
        level=getattr(logging, log_level.upper(), logging.INFO),
        format="%(asctime)s | %(levelname)-8s | %(name)s:%(lineno)d | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
        handlers=[logging.StreamHandler(sys.stdout)],
    )


def get_logger(name: str) -> logging.Logger:
    """Return a logger for the given module name."""
    return logging.getLogger(name)
