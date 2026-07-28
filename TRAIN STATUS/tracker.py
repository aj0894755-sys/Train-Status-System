"""
tracker.py
----------
Background live train tracker.

Runs train.refresh() periodically
using a daemon thread.
"""

from __future__ import annotations

import threading
import time
from typing import Any

from logging_config import logger
from exception import TrackerError



class LiveTracker:
    """
    Context manager that refreshes train data
    in a background thread.
    """


    def __init__(
        self,
        train: Any,
        interval_sec: int = 4
    ) -> None:


        if interval_sec <= 0:
            raise TrackerError(
                "interval_sec must be positive"
            )


        self.train = train
        self.interval = interval_sec

        self._active = False
        self._thread: threading.Thread | None = None
        self._tick_count = 0



    def _loop(self) -> None:

        while self._active:

            try:
                self.train.refresh()
                self._tick_count += 1


            except Exception:

                logger.exception(
                    "Error refreshing train %s",
                    self.train.number
                )


            time.sleep(
                self.interval
            )



    def __enter__(self):

        if self._thread is not None:

            raise TrackerError(
                "LiveTracker already running"
            )


        self._active = True


        self._thread = threading.Thread(
            target=self._loop,
            daemon=True,
            name=f"LiveTracker-{self.train.number}"
        )


        self._thread.start()


        logger.info(
            "LiveTracker started for train %s every %s seconds",
            self.train.number,
            self.interval
        )


        return self



    def __exit__(
        self,
        exc_type,
        exc_val,
        exc_tb
    ) -> bool:


        self._active = False


        if self._thread:

            self._thread.join(
                timeout=self.interval + 2
            )


        self._thread = None


        logger.info(
            "LiveTracker stopped for train %s after %s ticks",
            self.train.number,
            self._tick_count
        )


        return False



    @property
    def ticks(self) -> int:

        return self._tick_count