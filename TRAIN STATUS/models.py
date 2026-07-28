"""
models.py
---------
Data classes: Station, Stop, PNRRecord

These classes contain only data and logic.
No print/input here, making them reusable and testable.
"""

from __future__ import annotations

import datetime
import random
from typing import Optional

from exception import BookingError


# ---------------- Station ---------------- #

class Station:
    """
    Represents a railway station.
    """

    __slots__ = (
        "code",
        "name",
        "city",
        "state",
        "zone",
        "platforms",
        "elevation_m"
    )

    def __init__(
        self,
        code: str,
        name: str,
        city: str,
        state: str,
        zone: str,
        platforms: int,
        elevation_m: int = 0
    ) -> None:

        if not code:
            raise ValueError(
                "Station code cannot be empty"
            )

        if platforms <= 0:
            raise ValueError(
                "Platforms must be positive"
            )

        self.code = code.upper()
        self.name = name
        self.city = city
        self.state = state
        self.zone = zone
        self.platforms = platforms
        self.elevation_m = elevation_m


    def __repr__(self) -> str:
        return (
            f"Station({self.code!r}, {self.name!r})"
        )


    def __str__(self) -> str:
        return (
            f"{self.name} [{self.code}] - "
            f"{self.city}, {self.state}"
        )


    def __eq__(self, other) -> bool:
        return (
            isinstance(other, Station)
            and self.code == other.code
        )


    def __hash__(self) -> int:
        return hash(self.code)


    def __lt__(self, other) -> bool:

        if not isinstance(other, Station):
            return NotImplemented

        return self.name < other.name


    def brief(self) -> str:
        return f"{self.name:<28}{self.city}"


    def summary(self) -> str:
        return (
            f"{self.name} [{self.code}]\n"
            f"City: {self.city}\n"
            f"State: {self.state}\n"
            f"Zone: {self.zone}\n"
            f"Platforms: {self.platforms}\n"
            f"Elevation: {self.elevation_m} m"
        )



# ---------------- Stop ---------------- #

class Stop:

    __slots__ = (
        "station",
        "_arr_str",
        "_dep_str",
        "km",
        "day",
        "platform",
        "halt_min",
        "actual_arrival",
        "actual_departure",
        "passed"
    )

    def __init__(
        self,
        station,
        arr_str: str,
        dep_str: str,
        km: float,
        day: int = 1,
        platform: int = 1
    ) -> None:

        self.station = station
        self._arr_str = arr_str
        self._dep_str = dep_str
        self.km = km
        self.day = day
        self.platform = platform

        self.halt_min = self._calc_halt()

        self.actual_arrival = None
        self.actual_departure = None
        self.passed = False


    @staticmethod
    def _parse(t_str):

        if not t_str or t_str.startswith("-"):
            return None

        h, m = map(int, t_str.split(":"))
        return datetime.time(hour=h, minute=m)


    def _calc_halt(self):

        arr = self._parse(self._arr_str)
        dep = self._parse(self._dep_str)

        if arr and dep:

            a = datetime.datetime.combine(
                datetime.date.today(),
                arr
            )

            d = datetime.datetime.combine(
                datetime.date.today(),
                dep
            )

            diff = int((d-a).total_seconds()//60)

            if diff < 0:
                diff += 1440

            return diff

        return 0


    @property
    def scheduled_arr(self):
        return self._parse(self._arr_str)


    @property
    def scheduled_dep(self):
        return self._parse(self._dep_str)


    def scheduled_datetime(
        self,
        journey_date,
        use_departure=False
    ):

        t = (
            self.scheduled_dep
            if use_departure and self.scheduled_dep
            else self.scheduled_arr
            or self.scheduled_dep
            or datetime.time(0,0)
        )


        return (
            datetime.datetime.combine(
                journey_date,
                t
            )
            +
            datetime.timedelta(days=self.day-1)
        )


    def __str__(self):

        return (
            f"{self.station.code:<6}"
            f" Arr:{self._arr_str}"
            f" Dep:{self._dep_str}"
            f" {self.km} km"
        )


    def __repr__(self):

        return (
            f"Stop({self.station.code}, "
            f"{self.km} km)"
        )
# ---------------- PNRRecord ---------------- #

class PNRRecord:

    STATUSES = (
        "CNF",
        "RAC",
        "WL"
    )


    _CONFIRMED_CAPACITY = 64
    _RAC_CAPACITY = 10

    _existing_pnrs = set()



    def __init__(
        self,
        train,
        from_stn: Station,
        to_stn: Station,
        coach_class: str,
        passengers: int
    ):


        if passengers < 1:
            raise BookingError(
                "Passengers must be at least 1"
            )


        if passengers > 6:
            raise BookingError(
                "Maximum 6 passengers allowed"
            )


        self.pnr = self._gen_unique_pnr()

        self.train = train
        self.from_stn = from_stn
        self.to_stn = to_stn
        self.coach_class = coach_class
        self.passengers = passengers

        self.booked_on = (
            datetime.date.today()
            .isoformat()
        )

        self.fare = self._estimate_fare()

        (
            self.status,
            self.coach_no,
            self.berth_nos
        ) = self._simulate_booking()



    @classmethod
    def _gen_unique_pnr(cls):

        while True:

            pnr = (
                str(random.randint(1,9))
                +
                "".join(
                    random.choices(
                        "0123456789",
                        k=9
                    )
                )
            )


            if pnr not in cls._existing_pnrs:

                cls._existing_pnrs.add(pnr)

                return pnr



    def _estimate_fare(self):

        distance = self.train.total_distance


        rates = {

            "Sleeper (SL)": 0.85,
            "3rd AC (3A)": 2.10,
            "2nd AC (2A)": 3.00,
            "1st AC (1A)": 4.80,
            "General (GN)": 0.40

        }


        rate = rates.get(
            self.coach_class,
            1.0
        )


        return round(
            (distance * rate + 30)
            * self.passengers,
            2
        )



    def _simulate_booking(self):

        taken = random.randint(
            0,
            self._CONFIRMED_CAPACITY
            +
            self._RAC_CAPACITY
        )


        coach = random.choice(
            [
                "S1",
                "S2",
                "B1",
                "A1"
            ]
        )


        if taken < self._CONFIRMED_CAPACITY:

            status = "CNF"

            berths = [
                f"{random.randint(1,72)}LB"
                for _ in range(self.passengers)
            ]


        elif taken < (
            self._CONFIRMED_CAPACITY
            +
            self._RAC_CAPACITY
        ):

            status = "RAC"

            berths = [
                f"RAC{i}"
                for i in range(1,self.passengers+1)
            ]


        else:

            status = "WL"

            coach = "-"

            berths = [
                "Pending"
            ] * self.passengers


        return (
            status,
            coach,
            berths
        )



    def __str__(self):

        return (
            f"\nPNR Number : {self.pnr}\n"
            f"Train      : {self.train.number} "
            f"{self.train.name}\n"
            f"Route      : {self.from_stn.code} -> "
            f"{self.to_stn.code}\n"
            f"Class      : {self.coach_class}\n"
            f"Passengers : {self.passengers}\n"
            f"Status     : {self.status}\n"
            f"Fare       : Rs.{self.fare}"
        )



    def __repr__(self):

        return (
            f"PNRRecord("
            f"pnr={self.pnr!r}, "
            f"status={self.status!r})"
        )