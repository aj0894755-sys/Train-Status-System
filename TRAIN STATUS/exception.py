#exception.py
'''
Customer exception hierarchy menu.py catch RailwayError once at the top of the loop
(insted of base Ec=xcdption)means real bugs still surface with a tracebook in the Logs,while
excepted user-inpuit problems(unknown train,bad station,invatid route)get a clean one line message'''

class RailwayError(Exception):
    #Base class for all custom exceptions raised by this systems
    pass
class TrainNotFoundError(RailwayError):
    #Raised when a train number/search fragments matches nothing
    pass
class StationNotFoundError(RailwayError):
    #Raised when a station code  is not present i nthe databasse
    pass
class InvalidRouteError(RailwayError):
    #Raised when a sub-journey is not valid for the train route
    pass
class BookingError(RailwayError):
    #Raised when a PNR booking request cannot be fulfilled 
    pass
class TrackerError(RailwayError):
    #Raised for livetracker setup/lifecycles problem
    pass
