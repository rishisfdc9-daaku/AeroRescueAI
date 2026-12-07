"""Mock flight status API.

Stands in for a licensed aviation provider (Aviationstack, FlightAware
AeroAPI or Amadeus). The contract matches the payload AviationAPIService
expects from the Aviation_API Named Credential: a JSON object with the
flight number, route, status, reason and delay. Nothing here touches a
real airline system.
"""

import json

MOCK_FLIGHTS = {
    "AR101": {
        "flightNumber": "AR101",
        "origin": "HYD",
        "destination": "LHR",
        "status": "Cancelled",
        "reason": "Technical disruption",
        "delayMinutes": 0,
    },
    "AR205": {
        "flightNumber": "AR205",
        "origin": "HYD",
        "destination": "LHR",
        "status": "On Time",
        "reason": "",
        "delayMinutes": 0,
    },
    "AR307": {
        "flightNumber": "AR307",
        "origin": "HYD",
        "destination": "LHR",
        "status": "On Time",
        "reason": "",
        "delayMinutes": 0,
    },
    "AR118": {
        "flightNumber": "AR118",
        "origin": "HYD",
        "destination": "LHR",
        "status": "Delayed",
        "reason": "Late inbound aircraft",
        "delayMinutes": 45,
    },
}


class FlightNotFoundError(Exception):
    pass


class MockFlightAPI:
    """In-process mock of the external flight status endpoint."""

    def __init__(self, flights=None):
        self._flights = dict(MOCK_FLIGHTS if flights is None else flights)

    def get_flight_status(self, flight_number):
        """Return the status payload for a flight, as a JSON string."""
        record = self._flights.get(flight_number)
        if record is None:
            raise FlightNotFoundError("Unknown flight: {}".format(flight_number))
        return json.dumps(record)

    def get_flight_status_dict(self, flight_number):
        return json.loads(self.get_flight_status(flight_number))
