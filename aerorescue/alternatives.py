"""Alternative flight search.

Mirrors FindAlternativeFlights.cls: same origin and destination as the
disrupted flight, seats available, status On Time, departing within the
next 2 days, at most 5 options, earliest arrival first. Only flights
that exist in the store are ever returned — nothing is invented.
"""

from datetime import datetime, timedelta

MAX_OPTIONS = 5
SEARCH_WINDOW_DAYS = 2


def find_alternative_flights(disrupted_flight, flights, now=None):
    """Return up to 5 verified alternative flights for a disrupted flight."""
    now = now or datetime.now()
    cutoff = now + timedelta(days=SEARCH_WINDOW_DAYS)

    matches = [
        f for f in flights
        if f.flight_number != disrupted_flight.flight_number
        and f.origin == disrupted_flight.origin
        and f.destination == disrupted_flight.destination
        and f.available_seats > 0
        and f.status == "On Time"
        and f.departure_time > now
        and f.departure_time <= cutoff
    ]
    matches.sort(key=lambda f: f.arrival_time)
    return matches[:MAX_OPTIONS]
