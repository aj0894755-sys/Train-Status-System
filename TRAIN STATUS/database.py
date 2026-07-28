"""
database.py
------------
In-memory seed data only.
Creates Station objects and Train objects.
"""

from __future__ import annotations

from models import Station, Stop
from train import Train
from rail_enum import Zone, TrainType, CoachClass


def build_database() -> dict[str, Station]:
    """
    Creates all stations and trains in memory.
    Returns station dictionary (code -> Station).
    """

    Train.reset_registry()

    # ---------------- Stations ----------------

    raw: list[tuple] = [

        ("NDLS", "New Delhi", "New Delhi", "Delhi", Zone.NR, 16, 213),
        ("CNB", "Kanpur Central", "Kanpur", "UP", Zone.NR, 10, 126),
        ("ALD", "Prayagraj Jn", "Prayagraj", "UP", Zone.NR, 6, 98),
        ("MGS", "Mughal Sarai Jn", "Varanasi", "UP", Zone.ER, 8, 84),
        ("PNBE", "Patna Jn", "Patna", "Bihar", Zone.ER, 10, 53),
        ("HWH", "Howrah Jn", "Kolkata", "WB", Zone.ER, 23, 6),

        ("MAS", "Chennai Central", "Chennai", "Tamil Nadu", Zone.SR, 12, 7),
        ("SBC", "KSR Bengaluru", "Bengaluru", "Karnataka", Zone.SR, 10, 920),

        ("BCT", "Mumbai Central", "Mumbai", "Maharashtra", Zone.WR, 7, 11),
        ("PUNE", "Pune Jn", "Pune", "Maharashtra", Zone.CR, 6, 559),

        ("SC", "Secunderabad Jn", "Hyderabad", "Telangana", Zone.SCR, 10, 530),
        ("NGP", "Nagpur Jn", "Nagpur", "Maharashtra", Zone.CR, 8, 310),

        ("BPL", "Bhopal Jn", "Bhopal", "MP", Zone.WR, 5, 497),

        ("JP", "Jaipur Jn", "Jaipur", "Rajasthan", Zone.NR, 6, 431),
        ("ADI", "Ahmedabad Jn", "Ahmedabad", "Gujarat", Zone.WR, 7, 55),

        ("LKO", "Lucknow NR", "Lucknow", "UP", Zone.NR, 8, 111),

        ("VSKP", "Visakhapatnam", "Vizag", "AP", Zone.SCR, 6, 11),


        # Added missing stations
        ("AGC", "Agra Cantt", "Agra", "UP", Zone.NR, 6, 169),
        ("GWL", "Gwalior Jn", "Gwalior", "MP", Zone.NR, 4, 207),
        ("JHS", "Jhansi Jn", "Jhansi", "UP", Zone.NR, 5, 259),
    ]


    stations: dict[str, Station] = {
        data[0]: Station(*data)
        for data in raw
    }


    S = stations


    # ---------------- Train Creator ----------------

    def mk(
        num,
        name,
        ttype,
        zone,
        classes,
        stop_data
    ) -> Train:

        train = Train(
            number=num,
            name=name,
            train_type=ttype,
            zone=zone,
            coach_classes=classes
        )


        for code, arr, dep, km, day, pf in stop_data:

            train.add_stop(
                Stop(
                    S[code],
                    arr,
                    dep,
                    km,
                    day,
                    pf
                )
            )


        train.refresh()

        return train



    # ---------------- Trains ----------------


    mk(
        "12302",
        "Howrah Rajdhani Express",
        TrainType.RAJDHANI,
        Zone.NR,
        [
            CoachClass.AC1,
            CoachClass.AC2,
            CoachClass.AC3
        ],
        [

            ("NDLS","--:--","17:05",0,1,3),
            ("CNB","21:10","21:20",449,1,2),
            ("ALD","23:20","23:30",634,1,1),
            ("MGS","01:05","01:15",793,2,4),
            ("PNBE","03:00","03:15",994,2,2),
            ("HWH","09:55","--:--",1450,2,8)

        ]
    )



    mk(
        "12001",
        "Bhopal Shatabdi Express",
        TrainType.SHATABDI,
        Zone.NR,
        [
            CoachClass.AC1,
            CoachClass.AC2,
            CoachClass.CC
        ],
        [

            ("NDLS","--:--","06:00",0,1,1),
            ("AGC","07:40","07:42",195,1,2),
            ("GWL","08:55","08:57",321,1,1),
            ("JHS","10:25","10:27",410,1,3),
            ("BPL","14:00","--:--",707,1,1)

        ]
    )



    mk(
        "12221",
        "Mumbai Duronto Express",
        TrainType.DURONTO,
        Zone.WR,
        [
            CoachClass.AC1,
            CoachClass.AC2,
            CoachClass.AC3,
            CoachClass.SL
        ],
        [

            ("BCT","--:--","23:00",0,1,1),
            ("PUNE","02:00","02:10",192,2,3),
            ("SC","11:00","11:15",711,2,6),
            ("NGP","18:45","19:00",1052,2,2),
            ("NDLS","08:15","--:--",1447,3,4)

        ]
    )



    mk(
        "12658",
        "Chennai Mail",
        TrainType.EXPRESS,
        Zone.SR,
        [
            CoachClass.SL,
            CoachClass.AC3,
            CoachClass.AC2,
            CoachClass.GEN
        ],
        [

            ("MAS","--:--","22:00",0,1,3),
            ("VSKP","09:15","09:30",808,2,2),
            ("SC","16:45","17:00",1096,2,5),
            ("NGP","23:30","23:45",1437,2,1),
            ("NDLS","20:00","--:--",2180,3,7)

        ]
    )



    mk(
        "12483",
        "Amritsar Express",
        TrainType.SUPERFAST,
        Zone.NR,
        [
            CoachClass.SL,
            CoachClass.AC3,
            CoachClass.GEN
        ],
        [

            ("BCT","--:--","11:00",0,1,2),
            ("ADI","14:00","14:15",493,1,4),
            ("JP","20:30","20:45",987,1,3),
            ("NDLS","00:30","00:45",1425,2,6),
            ("LKO","06:15","06:30",1747,2,1)

        ]
    )


    return stations