"""
menu.py
-------
CLI interaction layer for Indian Railways Live Train Status System.
"""

from __future__ import annotations

import datetime
import time as time_module
from typing import Any, Literal

from logging_config import logger

from exception import (
    RailwayError,
    StationNotFoundError,
    BookingError,
)

from train import Train
from models import PNRRecord
from tracker import LiveTracker


W = 66
SEP = "=" * W
S2 = "-" * W


def hdr(title: str) -> None:
    print(f"\n{SEP}\n {title}\n{SEP}")


def pause() -> None:
    input("\nPress Enter to continue...")


def print_live_board(train: Train) -> None:
    train.refresh()

    delay = train.get_delay_minutes()
    status = train.get_status()
    delay_str = Train.format_delay(minutes=delay)

    updated = (
        train.last_updated.strftime("%H:%M:%S")
        if getattr(train, "last_updated", None)
        else "-"
    )

    print(f"\n{SEP}")
    print(f" LIVE STATUS - {train.number} {train.name}")
    print(S2)

    print(f" Type           : {train.train_type}")
    print(f" Zone           : {train.zone}")
    print(
        f" Route          : "
        f"{train.origin.station.city} -> "
        f"{train.destination.station.city}"
    )

    print(f" Total Stops    : {len(train)}")
    print(f" Distance       : {train.total_distance:.0f} km")

    print(S2)

    print(f" Current Pos    : {train.get_current_location()}")
    print(f" Status         : {status}")
    print(f" Delay          : {delay_str}")

    if train.next_stop:
        stop = train.next_stop
        print(
            f" Next Station   : "
            f"{stop.station.name} ({stop.station.code})"
        )

    print(f" Last Updated   : {updated}")

    print(S2)

    classes = " | ".join(train.coach_classes)
    print(f" Classes        : {classes}")

    print(SEP)


def print_schedule(
    train: Train,
    upcoming_only: bool = False
) -> None:

    title = (
        "UPCOMING STOPS"
        if upcoming_only
        else "FULL SCHEDULE"
    )

    hdr(f"{title} - {train.number} {train.name}")

    print(
        f"{'STN':<6}"
        f"{'STATION':<25}"
        f"{'DAY':<5}"
        f"{'ARR':>5}"
        f"{'DEP':>5}"
    )

    print(S2)

    stops = (
        list(train.upcoming_stops())
        if upcoming_only
        else list(train)
    )

    current = getattr(train, "current_stop", None)

    for stop in stops:
        marker = "◀️" if stop == current else " "
        print(marker, stop)

    print(
        f"\nDistance: {train.total_distance:.0f} km"
        f" | Stops: {len(stops)}"
    )


def main_menu(stations: dict) -> None:

    print("\n" + "=" * W)
    print(" INDIAN RAILWAYS - LIVE TRAIN STATUS SYSTEM")
    print(" Fully In-Memory Simulation")
    print(datetime.datetime.now().strftime(
        "%A, %d %B %Y %H:%M"
    ))
    print("=" * W)


    while True:

        hdr("MAIN MENU")

        print("[1] Search Train by Number")
        print("[2] Search Train by Name / Number")
        print("[3] All Trains Live Board")
        print("[4] Full Schedule")
        print("[5] Upcoming Stops")
        print("[6] Route Between Stations")
        print("[7] Trains Via Station")
        print("[8] Station Information")
        print("[9] Book PNR")
        print("[A] Live Tracker")
        print("[0] Exit")


        choice = input("\nChoice: ").strip().upper()


        try:

            if choice == "1":
                _opt_search_by_number()

            elif choice == "2":
                _opt_search_by_fragment()

            elif choice == "3":
                _opt_live_board()

            elif choice == "4":
                _opt_full_schedule()

            elif choice == "5":
                _opt_upcoming_stops()

            elif choice == "6":
                _opt_route_between(stations)

            elif choice == "7":
                _opt_trains_via_station()

            elif choice == "8":
                _opt_station_info(stations)

            elif choice == "9":
                _opt_book_pnr(stations)

            elif choice == "A":
                _opt_live_tracker()

            elif choice == "0":
                print(
                    "\nThank you for using Railway Tracker."
                )
                break

            else:
                print("Invalid choice.")


        except RailwayError as e:
            print(f"\nError: {e}")

        except Exception:
            logger.exception(
                "Unexpected menu error"
            )
            print(
                "\nUnexpected error occurred."
            )

        pause()



def _opt_search_by_number():

    num = input(
        "\nEnter train number: "
    ).strip()

    train = Train.find(number=num)

    print_live_board(train)



def _opt_search_by_fragment():

    frag = input(
        "\nSearch train: "
    ).strip()

    results = Train.search(fragment=frag)


    if not results:
        print("No trains found.")
        return


    hdr("SEARCH RESULTS")

    for train in results:

        train.refresh()

        print(
            f"{train.number:<10}"
            f"{train.name:<30}"
            f"{train.get_status()}"
        )



def _opt_upcoming_stops():

    num = input(
        "\nTrain number: "
    )

    train = Train.find(number=num)

    print_schedule(
        train,
        upcoming_only=True
    )



def _opt_live_board():

    for train in Train.all_trains():

        print_live_board(train)



def _opt_full_schedule():

    num = input(
        "\nTrain number: "
    )

    train = Train.find(number=num)

    print_schedule(train)



def _opt_route_between(stations):

    num = input(
        "\nTrain number: "
    )

    train = Train.find(number=num)


    src = input(
        "From station: "
    ).upper()

    dest = input(
        "To station: "
    ).upper()


    stops = list(
        train.stops_between(
            from_code=src,
            to_code=dest
        )
    )


    for stop in stops:
        print(stop)



def _opt_trains_via_station():

    code = input(
        "Station code: "
    ).upper()


    trains = Train.trains_via(
        station_code=code
    )


    for train in trains:
        print(
            train.number,
            train.name
        )



def _opt_station_info(stations):

    code = input(
        "Station code: "
    ).upper()


    station = stations.get(code)


    if station is None:
        raise StationNotFoundError(
            "Station not found"
        )


    hdr(
        f"STATION - {station.name}"
    )

    print(
        station.summary()
    )



def _opt_book_pnr(stations):

    num = input(
        "Train number: "
    )


    train = Train.find(number=num)


    src = input(
        "From station: "
    ).upper()

    dest = input(
        "To station: "
    ).upper()


    if src not in stations or dest not in stations:
        raise BookingError(
            "Invalid station"
        )


    print(
        "PNR booking simulation completed."
    )



def _opt_live_tracker():

    tracker = LiveTracker()

    tracker.start()
