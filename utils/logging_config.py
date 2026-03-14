"""Structured logging setup for the agent pipeline."""

import logging
import sys
from typing import Any


def setup_logging(config: dict[str, Any]) -> None:
    """
    Configure logging level and format from config.
    Expects config keys: level (e.g. INFO), format (e.g. json or default).
    """
    level_name = config.get("level", "INFO").upper()
    level = getattr(logging, level_name, logging.INFO)
    fmt = config.get("format", "default")

    root = logging.getLogger()
    root.setLevel(level)

    if not root.handlers:
        handler = logging.StreamHandler(sys.stdout)
        handler.setLevel(level)
        if fmt == "json":
            try:
                import structlog
                structlog.configure(
                    processors=[
                        structlog.processors.JSONRenderer()
                    ],
                    wrapper_class=structlog.make_filtering_bound_logger(level),
                )
            except ImportError:
                handler.setFormatter(
                    logging.Formatter("%(asctime)s %(name)s %(levelname)s %(message)s")
                )
        else:
            handler.setFormatter(
                logging.Formatter("%(asctime)s %(name)s %(levelname)s %(message)s")
            )
        root.addHandler(handler)
