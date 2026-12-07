#!/usr/bin/env python3
"""Passenger optimizer — capacity-constrained recovery allocation.

When 280 passengers compete for 20 alternative seats,
first-come-first-served wastes scarce capacity. This script assigns
passengers greedily by priority (special assistance first, then missed
connections, then risk score), minimising a weighted assignment cost:

    cost = 0.40 * missed-connection risk
         + 0.30 * additional arrival delay
         + 0.20 * recovery cost
         + 0.10 * passenger inconvenience

Hard rules are never traded away for a lower cost: one assignment per
passenger, seat capacity per flight, same route, valid cabin, consent.
Unassigned passengers are flagged for human follow-up.

Google OR-Tools (linear assignment) is the production-grade
replacement for this greedy pass. It is not installed in this
environment, so the working model uses the greedy algorithm with the
same objective weights. If OR-Tools is available, the same cost
matrix can be solved exactly with its linear assignment solver.

Run from the project root:  python3 ai-models/passenger-optimizer.py
"""

import os
import random
import sys
from datetime import datetime, timedelta

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from aerorescue import Flight, Booking, optimize_assignments  # noqa: E402
from aerorescue.optimizer import WEIGHTS  # noqa: E402

NOW = datetime(2026, 12, 8, 2, 0, 0)


def main():
    rng = random.Random(42)
    ar101 = Flight("AR101", "HYD", "LHR",
                   NOW + timedelta(hours=2), NOW + timedelta(hours=12),
                   status="Cancelled", available_seats=0)
    flights = [
        Flight("AR205", "HYD", "LHR",
               NOW + timedelta(hours=6, minutes=30), NOW + timedelta(hours=12),
               available_seats=12),
        Flight("AR307", "HYD", "LHR",
               NOW + timedelta(hours=10, minutes=15),
               NOW + timedelta(hours=15, minutes=45),
               available_seats=8),
    ]
    bookings = []
    for i in range(280):
        b = Booking("AR{:06d}".format(100000 + i), "Passenger {:03d}".format(i + 1),
                    ar101, risk_score=100,
                    special_assistance=(i < 15),
                    cabin_class=rng.choice(["Economy", "Economy", "Business"]))
        bookings.append(b)

    assignments, unassigned = optimize_assignments(
        bookings, flights, ar101.arrival_time)
    per_flight = {}
    for _, flight, _ in assignments:
        per_flight[flight.flight_number] = per_flight.get(flight.flight_number, 0) + 1

    print("Passenger optimizer — AR-101 recovery allocation")
    print("Objective weights: " + ", ".join(
        "{}={:.0%}".format(k.replace("_", " "), v) for k, v in WEIGHTS.items()))
    print("Passengers: 280, alternative seats: 20")
    for number, count in sorted(per_flight.items()):
        print("  {} assigned: {}".format(number, count))
    print("Assigned: {}, unassigned (human follow-up): {}".format(
        len(assignments), len(unassigned)))
    avg_cost = sum(c for _, _, c in assignments) / max(len(assignments), 1)
    print("Average assignment cost: {:.3f} (lower is better)".format(avg_cost))
    print("First 5 assignments:")
    for booking, flight, cost in assignments[:5]:
        print("  {} -> {}  cost {:.3f}  assistance={}".format(
            booking.pnr, flight.flight_number, cost,
            booking.special_assistance))


if __name__ == "__main__":
    main()
