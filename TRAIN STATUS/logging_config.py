import logging
import sys

def configure_logging(level: int = logging.INFO) -> logging.Logger:
    """Configure and return the root application logger.
    Idempotent: calling this more than once will not duplicate handlers.
    """
    logger = logging.getLogger("railway")

    if logger.handlers:
        return logger

    logger.setLevel(level)

    handler = logging.StreamHandler(sys.stderr)
    handler.setFormatter(
        logging.Formatter(
            fmt="%(asctime)s | %(levelname)-7s | %(message)s",
            datefmt="%H:%M:%S",
        )
    )

    logger.addHandler(handler)
    logger.propagate = False

    return logger


logger: logging.Logger = configure_logging()