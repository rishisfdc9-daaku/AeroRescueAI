#!/usr/bin/env python3
"""AeroRescue AI — end-to-end demo of the AR-101 scenario.

Flight AR-101 (Hyderabad to London) is cancelled with 280 passengers
on board: 85 have onward connections, 40 need accommodation and 15
need special assistance. The demo scores every booking, finds the
verified alternatives (AR205 with 12 seats, AR307 with 8), rebooks one
passenger and shows the seat count move 12 -> 11.

All data is fictional and generated in memory. Run from the project
root:  python3 demo/run_demo.py
"""

import os
import random
import sys
from datetime import datetime, timedelta

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from aerorescue import (  # noqa: E402
    calculate_risk, classify_risk, Flight, Booking, RecoveryRequest,
    MockFlightAPI, find_alternative_flights, RebookingService,
    missed_connection_probability, optimize_assignments,
)

NOW = datetime(2026, 12, 8, 2, 0, 0)


def build_scenario():
    """Build the fictional AR-101 disruption with 280 bookings."""
    rng = random.Random(42)
    ar101 = Flight("AR101", "HYD", "LHR",
                   NOW + timedelta(hours=2), NOW + timedelta(hours=12),
                   status="On Time", delay_minutes=0, available_seats=0)
    ar205 = Flight("AR205", "HYD", "LHR",
                   NOW + timedelta(hours=6, minutes=30),
                   NOW + timedelta(hours=12),
                   status="On Time", available_seats=12)
    ar307 = Flight("AR307", "HYD", "LHR",
                   NOW + timedelta(hours=10, minutes=15),
                   NOW + timedelta(hours=15, minutes=45),
                   status="On Time", available_seats=8)
    ar118 = Flight("AR118", "HYD", "LHR",
                   NOW + timedelta(hours=4), NOW + timedelta(hours=14),
                   status="Delayed", delay_minutes=45, available_seats=3)
    lhr_jfk = Flight("BA117", "LHR", "JFK",
                     NOW + timedelta(hours=13, minutes=30),
                     NOW + timedelta(hours=21),
                     status="On Time", available_seats=40)

    bookings = []
    for i in range(280):
        has_connection = i < 85
        needs_room = i < 40
        needs_help = i < 15
        bookings.append(Booking(
            pnr="AR{:06d}".format(100000 + i),
            passenger_name="Passenger {:03d}".format(i + 1),
            flight=ar101,
            connecting_flight=lhr_jfk if has_connection else None,
            special_assistance=needs_help,
            needs_accommodation=needs_room,
            cabin_class=rng.choice(["Economy", "Economy", "Economy",
                                    "Premium Economy", "Business"]),
            ticket_price=round(rng.uniform(420.0, 1450.0), 2),
        ))
    # The passenger we follow through rebooking.
    demo_booking = bookings[0]
    demo_booking.pnr = "DEMO123"
    demo_booking.passenger_name = "Demo Passenger"
    return ar101, [ar205, ar307, ar118], bookings, demo_booking


def main():
    ar101, alternatives, bookings, demo_booking = build_scenario()
    api = MockFlightAPI()
    service = RebookingService()

    print("AeroRescue AI — AR-101 disruption demo")
    print("Flight AR-101 HYD -> LHR, 280 passengers on board")
    print("85 missed connections, 40 need accommodation, "
          "15 need special assistance")
    print()

    # 1. Cancel the flight.
    ar101.status = "Cancelled"
    ar101.disruption_reason = "Technical disruption"
    print("1. Flight AR-101 status: {}".format(api.get_flight_status_dict("AR101")["status"]))
    print("   Mock API reason: {}".format(api.get_flight_status_dict("AR101")["reason"]))
    print()

    # 2. Score every booking.
    for b in bookings:
        b.risk_score = calculate_risk(b, ar101, b.connecting_flight)
        b.status = "Affected" if b.risk_score >= 60 else "Confirmed"
    affected = [b for b in bookings if b.status == "Affected"]
    bands = {}
    for b in bookings:
        bands[classify_risk(b.risk_score)] = bands.get(classify_risk(b.risk_score), 0) + 1
    print("2. Risk scoring: {} of 280 bookings scored".format(len(bookings)))
    print("   Affected bookings: {} (risk >= 60)".format(len(affected)))
    print("   Risk bands: " + ", ".join(
        "{}={}".format(k, bands.get(k, 0))
        for k in ("Critical", "High", "Medium", "Low")))
    print("   Demo passenger DEMO123 risk score: {} ({})".format(
        demo_booking.risk_score, classify_risk(demo_booking.risk_score)))
    print()

    # 3. Connection-risk model on one tight connection.
    p = missed_connection_probability(
        delay_minutes=75, buffer_minutes=90, weather_severity=2,
        terminal_change=True, historical_delay_minutes=35)
    print("3. Connection-risk model: 75-min delay, 90-min buffer, "
          "moderate weather, terminal change")
    print("   Missed-connection probability: {:.2f}".format(p))
    print()

    # 4. Find verified alternatives.
    found = find_alternative_flights(ar101, alternatives, now=NOW)
    print("4. Alternative flights for AR-101:")
    for f in found:
        print("   {} {} -> {}  dep {}  arr {}  seats: {}  ({})".format(
            f.flight_number, f.origin, f.destination,
            f.departure_time.strftime("%H:%M"), f.arrival_time.strftime("%H:%M"),
            f.available_seats, f.status))
    print()

    # 5. Optimizer: 280 passengers, 20 alternative seats.
    assignments, unassigned = optimize_assignments(
        affected, found, ar101.arrival_time)
    print("5. Optimizer: {} passengers placed on {} alternative seats, "
          "{} unassigned (flagged for human follow-up)".format(
              len(assignments), sum(f.available_seats for f in found),
              len(unassigned)))
    print()

    # 6. Rebook the demo passenger onto AR205.
    ar205 = found[0]
    print("6. Rebooking DEMO123 onto {} (seats before: {})".format(
        ar205.flight_number, ar205.available_seats))
    request = RecoveryRequest(
        request_id="RR-000145",
        booking=demo_booking,
        alternative_flight=ar205,
        passenger_consent=True,
        status="Approved",
        ai_recommendation="AR205 is the earliest verified alternative "
                          "with seats available.",
    )
    result = service.rebook(request, now=NOW)
    print("   " + result)
    print("   Booking flight: AR101 -> {}".format(demo_booking.flight.flight_number))
    print("   Booking status: {}".format(demo_booking.status))
    print("   {} seats: 12 -> {}".format(ar205.flight_number, ar205.available_seats))
    print("   Recovery request RR-000145 status: {}".format(request.status))
    print()
    print("Demo complete. No real passengers, flights or bookings were involved.")


if __name__ == "__main__":
    main()
