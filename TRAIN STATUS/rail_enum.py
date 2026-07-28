#enum.py
'''
class -based "enums" plain classes used aas namespaces  of steing constraints.
this matches the reference design(no enum module import needed) and is intentionally simple:
TrainStatus,TrainType,CoachesClass,Zone.

'''
class TrainStatus:
    NOT_STARTED = 'Not Started'
    ON_TIME="Running on time"
    LATE="Running late"
    EARLY="Running early"
    AT_STATION="Halted at station"
    DEPARTED="Departed"
    ARRIVED="Arrived at Destination"
    CANCELLED="Cancelled"

    ALL:tuple[str, ...] = (NOT_STARTED, ON_TIME, LATE, EARLY, AT_STATION, DEPARTED, ARRIVED, CANCELLED)
class TrainType:
    
    RAJDHANI="Rajdhani express"
    SHATABDI="Shatabdi"
    RAJDHANI="Rajdhani express"

    DURONTO="Duronto express"
    SUPERFAST="Superfast express"
    EXPRESS="Express/mail"
    PASSENGER="Passenger"
    JAN_SHATA="Jan Shatabdi"
    GARIB_RATH="Garib Rath" 
class CoachClass:
    SL="Sleeper"
    AC3="AC 3 Tier"
    AC2="AC 2 Tier"
    AC1="AC 1 Tier"
    CC="Chair Car"
    EC="Executive Class"
    GEN="General"
class Zone:
    NR="Northern Railway"
    SR="Southern Railway"
    ER="Eastern Railway"
    WR="Western Railway"
    CR="Central Railway"
    SCR="South Central Railway"
    NER="North Eastern Railway"
    NFR="North Frontier Railway"
    ECR="East  Central Railway"
    
    






