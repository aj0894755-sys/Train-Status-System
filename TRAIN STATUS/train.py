"""
train.py
--------
Train model class.
Handles route, live status, delay simulation and searching.
"""

from __future__ import annotations

import datetime
import random
import threading
import functools

from typing import Any, Optional, Generator, Callable

from logging_config import logger
from trackable import Trackable
from exception import (
    TrainNotFoundError,
    StationNotFoundError,
    InvalidRouteError
)

from rail_enum import TrainStatus



def timed_update(func: Callable):

    @functools.wraps(func)
    def wrapper(self, *args, **kwargs):

        result = func(self, *args, **kwargs)

        self._last_updated = datetime.datetime.now()

        return result

    return wrapper



class Train(Trackable):

    _registry: dict[str, "Train"] = {}


    def __init__(
        self,
        number: str,
        name: str,
        train_type: str,
        zone: str,
        coach_classes: list[str]
    ) -> None:


        if not number or not name:
            raise ValueError(
                "Train number and name are required"
            )


        self.number = number
        self.name = name
        self.train_type = train_type
        self.zone = zone
        self.coach_classes = coach_classes


        self._stops: list[Any] = []

        self._cur_idx = 0
        self._delay_min = 0

        self._status = TrainStatus.NOT_STARTED

        self._last_updated: Optional[
            datetime.datetime
        ] = None


        self._cancelled = False


        self._journey_start_date = (
            datetime.date.today()
        )


        self._lock = threading.Lock()


        Train._registry[number] = self



    def add_stop(self, stop: Any) -> None:

        self._stops.append(stop)



    @property
    def origin(self):

        return (
            self._stops[0]
            if self._stops
            else None
        )



    @property
    def destination(self):

        return (
            self._stops[-1]
            if self._stops
            else None
        )



    @property
    def total_distance(self):

        return (
            self._stops[-1].km
            if self._stops
            else 0.0
        )



    @property
    def total_stops(self):

        return len(self._stops)



    @property
    def current_stop(self):

        with self._lock:
            return (
                self._stops[self._cur_idx]
                if self._stops
                else None
            )



    @property
    def next_stop(self):

        with self._lock:

            index = self._cur_idx + 1

            if index < len(self._stops):
                return self._stops[index]

            return None



    @property
    def last_updated(self):

        return self._last_updated



    def get_current_location(self):

        stop = self.current_stop

        return (
            stop.station.name
            if stop
            else "Unknown"
        )



    def get_delay_minutes(self):

        with self._lock:
            return self._delay_min



    def get_status(self):

        with self._lock:
            return self._status



    @timed_update
    def refresh(self):

        with self._lock:


            if self._cancelled:

                self._status = TrainStatus.CANCELLED

                return



            if not self._stops:

                return



            now = datetime.datetime.now()

            index = self._cur_idx



            for i in range(
                self._cur_idx,
                len(self._stops)
            ):

                stop = self._stops[i]


                scheduled = (
                    stop.scheduled_datetime(
                        self._journey_start_date,
                        use_departure=True
                    )
                )


                effective = (
                    scheduled
                    +
                    datetime.timedelta(
                        minutes=self._delay_min
                    )
                )


                if effective <= now:
                    index = i

                else:
                    break



            self._cur_idx = index



            for i, stop in enumerate(self._stops):

                stop.passed = i < index



            drift = random.choice(
                [-3,-2,-1,0,0,1,2,3,5]
            )


            self._delay_min = max(
                -15,
                self._delay_min + drift
            )



            if index == len(self._stops)-1:

                self._status = TrainStatus.ARRIVED


            else:

                self._status = (
                    self._status_from_delay(
                        self._delay_min
                    )
                )



            logger.debug(
                "Train %s refreshed",
                self.number
            )



    @staticmethod
    def _status_from_delay(delay:int):

        if delay > 5:
            return TrainStatus.LATE

        if delay < -2:
            return TrainStatus.EARLY

        return TrainStatus.ON_TIME



    def cancel(self):

        with self._lock:

            self._cancelled = True

            self._status = TrainStatus.CANCELLED


        return (
            f"Train {self.number} "
            f"{self.name} has been CANCELLED."
        )



    def upcoming_stops(self):

        with self._lock:

            index = self._cur_idx


        yield from self._stops[index:]



    def passed_stops(self):

        with self._lock:

            index = self._cur_idx


        yield from self._stops[:index]



    def stops_between(
        self,
        from_code:str,
        to_code:str
    ):


        codes = [
            s.station.code
            for s in self._stops
        ]


        from_code = from_code.upper()
        to_code = to_code.upper()



        if from_code not in codes:

            raise StationNotFoundError(
                from_code
            )


        if to_code not in codes:

            raise StationNotFoundError(
                to_code
            )



        start = codes.index(from_code)

        end = codes.index(to_code)



        if start >= end:

            raise InvalidRouteError(
                "Invalid route"
            )



        yield from self._stops[start:end+1]



    # Iterator

    def __iter__(self):

        return iter(self._stops)



    def __len__(self):

        return len(self._stops)



    def __getitem__(self,index):

        return self._stops[index]



    def __contains__(self,station_code):

        return any(
            s.station.code == station_code.upper()
            for s in self._stops
        )



    def __repr__(self):

        return (
            f"Train({self.number!r}, "
            f"{self.name!r}, "
            f"stops={len(self._stops)})"
        )



    def __str__(self):

        return (
            f"[{self.number}] "
            f"{self.name} | "
            f"{self.train_type}"
        )



    def __eq__(self,other):

        return (
            isinstance(other,Train)
            and self.number == other.number
        )



    def __hash__(self):

        return hash(self.number)



    def live_summary(self):

        return (
            f"{self.number:<8}"
            f"{self.name:<30}"
            f"{self.get_status():<15}"
            f"{self.get_current_location()}"
        )



    @classmethod
    def find(cls,number):

        train = cls._registry.get(number)


        if not train:

            raise TrainNotFoundError(
                f"Train {number} not found"
            )


        return train



    @classmethod
    def search(cls,fragment):

        fragment = fragment.lower()


        return [
            t
            for t in cls._registry.values()
            if fragment in t.name.lower()
            or fragment in t.number.lower()
        ]



    @classmethod
    def all_trains(cls):

        return list(
            cls._registry.values()
        )



    @classmethod
    def trains_via(cls,station_code):

        return [
            t
            for t in cls._registry.values()
            if station_code.upper() in t
        ]



    @classmethod
    def reset_registry(cls):

        cls._registry.clear()



    @staticmethod
    def format_delay(minutes):

        if minutes == 0:

            return "On Time"


        hours, mins = divmod(
            abs(minutes),
            60
        )


        tag = (
            "Late"
            if minutes > 0
            else "Early"
        )


        if hours:

            return f"{hours}h {mins}m {tag}"


        return f"{mins}m {tag}"



    @staticmethod
    def minutes_to_hhmm(total_minutes):

        h, m = divmod(
            total_minutes,
            60
        )

        return f"{h:02d}:{m:02d}"