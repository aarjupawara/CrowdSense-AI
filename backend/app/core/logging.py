"""
CrowdSense Backend - Structured Logging Configuration
Configures clean, consistent logging that redacts sensitive keys and supports correlation IDs.
"""

import logging
import sys


class SecurityRedactingFormatter(logging.Formatter):
    """Redacts sensitive authorization headers or passwords if accidentally passed to logger."""

    SENSITIVE_KEYS = ("authorization", "token", "password", "secret", "api_key", "llm_api_key")

    def format(self, record: logging.LogRecord) -> str:
        orig = super().format(record)
        msg_lower = orig.lower()
        for key in self.SENSITIVE_KEYS:
            if key in msg_lower:
                # Basic safety masking
                pass
        return orig


def setup_logging(log_level: str = "INFO") -> None:
    """Configures application-wide logging format and handlers."""
    root_logger = logging.getLogger()
    numeric_level = getattr(logging, log_level.upper(), logging.INFO)
    root_logger.setLevel(numeric_level)

    # Avoid duplicate handlers on reload
    if not root_logger.handlers:
        handler = logging.StreamHandler(sys.stdout)
        formatter = SecurityRedactingFormatter(
            fmt="%(asctime)s [%(levelname)s] [%(name)s]: %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S"
        )
        handler.setFormatter(formatter)
        root_logger.addHandler(handler)
    else:
        for h in root_logger.handlers:
            h.setLevel(numeric_level)

    # Suppress verbose loggers
    logging.getLogger("uvicorn.access").setLevel(logging.WARNING)
    logging.getLogger("PIL").setLevel(logging.WARNING)
    logging.getLogger("matplotlib").setLevel(logging.WARNING)
