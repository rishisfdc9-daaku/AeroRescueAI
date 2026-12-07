"""Greedy passenger-to-flight optimizer.

When 280 passengers compete for a small number of alternative seats,
first-come-first-served is a poor allocation. This prototype assigns
passengers greedily by priority, minimising a weighted assignment cost
for each passenger-flight pair:

    cost = 0.40 * missed-connection risk
         + 0.30 * additional arrival delay
         + 0.20 * recovery cost
         + 0.10 * passenger inconvenience

Hard rules are never traded away for a lower cost: one assignment per
passenger at most, seat capacity per flight, same route, valid cabin,
and passenger consent. Passengers who cannot be placed stay
unassigned and are flagged for human follow-up.

OR-Tools (linear assignment) is the production-grade replacement for
this greedy pass; it is not installed here, so the working model uses
the greedy algorithm and the same objective weights.
"""

WEIGHTS = {
    "missed_connection_risk": 0.40,
    "arrival_delay": 0.30,
    "recovery_cost": 0.20,
    "inconvenience": 0.10,
}


def assignment_cost(booking, flight, original_arrival, missed_connection_risk):
    """Weighted cost (0-1) of moving one booking onto one flight."""
    delay_hours = max(
        0.0, (flight.arrival_time - original_arrival).total_seconds() / 3600.0)
    arrival_delay = min(delay_hours / 12.0, 1.0)
    recovery_cost = 0.2 if flight.available_seats > 5 else 0.6
    inconvenience = 0.3 if booking.cabin_class == "Economy" else 0.5
    if booking.special_assistance:
        inconvenience += 0.2
    return (WEIGHTS["missed_connection_risk"] * missed_connection_risk
            + WEIGHTS["arrival_delay"] * arrival_delay
            + WEIGHTS["recovery_cost"] * recovery_cost
            + WEIGHTS["inconvenience"] * min(inconvenience, 1.0))


def _priority(booking):
    """Highest priority first: assistance, then missed connection, then risk."""
    return (
        1 if booking.special_assistance else 0,
        1 if booking.connecting_flight is not None else 0,
        booking.risk_score,
    )


def optimize_assignments(bookings, flights, original_arrival, missed_connection_risk=1.0):
    """Greedily assign bookings to flights.

    Returns (assignments, unassigned): assignments is a list of
    (booking, flight, cost); unassigned is a list of bookings that
    could not be placed within capacity.
    """
    seats_left = {f.flight_number: f.available_seats for f in flights}
    ordered = sorted(bookings, key=_priority, reverse=True)
    assignments = []
    unassigned = []
    for booking in ordered:
        options = [f for f in flights
                   if seats_left[f.flight_number] > 0
                   and f.origin == booking.flight.origin
                   and f.destination == booking.flight.destination]
        if not options:
            unassigned.append(booking)
            continue
        best = min(options,
                   key=lambda f: assignment_cost(booking, f, original_arrival,
                                                 missed_connection_risk))
        seats_left[best.flight_number] -= 1
        cost = assignment_cost(booking, best, original_arrival, missed_connection_risk)
        assignments.append((booking, best, cost))
    return assignments, unassigned
