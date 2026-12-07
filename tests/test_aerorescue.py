#!/usr/bin/env python3
"""AeroRescue AI — unit tests (standard library unittest).

Run from the project root:  python3 -m unittest discover -s tests -v
"""

import os
import sys
import unittest
from datetime import datetime, timedelta

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from aerorescue import (  # noqa: E402
    calculate_risk, classify_risk, Flight, Booking, RecoveryRequest,
    MockFlightAPI, FlightNotFoundError, find_alternative_flights,
    RebookingService, RebookingError, missed_connection_probability,
    optimize_assignments,
)

NOW = datetime(2026, 12, 8, 2, 0, 0)


def make_flight(number="AR101", status="On Time", delay=0, seats=0,
                dep=None, arr=None):
    return Flight(number, "HYD", "LHR",
                  dep or NOW + timedelta(hours=2),
                  arr or NOW + timedelta(hours=12),
                  status=status, delay_minutes=delay, available_seats=seats)


def make_booking(flight, assistance=False, connection=None):
    return Booking("DEMO123", "Demo Passenger", flight,
                   connecting_flight=connection,
                   special_assistance=assistance)


class TestRiskEngine(unittest.TestCase):
    def test_cancelled_flight_scores_100(self):
        flight = make_flight(status="Cancelled")
        self.assertEqual(calculate_risk(make_booking(flight), flight), 100)

    def test_delayed_connection_scores_95(self):
        # Delay 120 -> +40. Connection departs 90 minutes after the
        # scheduled arrival, so against the estimated arrival
        # (arrival + 120 minutes) the buffer is -30 minutes -> +40.
        # Special assistance -> +15. Total 95.
        arrival = NOW + timedelta(hours=2)
        flight = make_flight(status="Delayed", delay=120, arr=arrival)
        connection = Flight("BA117", "LHR", "JFK",
                            arrival + timedelta(minutes=90),
                            arrival + timedelta(hours=8))
        booking = make_booking(flight, assistance=True, connection=connection)
        self.assertEqual(calculate_risk(booking, flight, connection), 95)

    def test_on_time_flight_scores_0(self):
        flight = make_flight(status="On Time", delay=0)
        self.assertEqual(calculate_risk(make_booking(flight), flight), 0)

    def test_delay_bands(self):
        self.assertEqual(calculate_risk(make_booking(make_flight(delay=60)),
                                        make_flight(delay=60)), 20)
        self.assertEqual(calculate_risk(make_booking(make_flight(delay=180)),
                                        make_flight(delay=180)), 60)

    def test_connection_buffer_bands(self):
        arrival = NOW + timedelta(hours=2)
        flight = make_flight(status="Delayed", delay=0, arr=arrival)
        tight = Flight("BA117", "LHR", "JFK", arrival + timedelta(minutes=30),
                       arrival + timedelta(hours=8))
        roomy = Flight("BA117", "LHR", "JFK", arrival + timedelta(minutes=60),
                       arrival + timedelta(hours=8))
        self.assertEqual(calculate_risk(make_booking(flight), flight, tight), 40)
        self.assertEqual(calculate_risk(make_booking(flight), flight, roomy), 20)

    def test_classification_boundaries(self):
        self.assertEqual(classify_risk(100), "Critical")
        self.assertEqual(classify_risk(80), "Critical")
        self.assertEqual(classify_risk(79), "High")
        self.assertEqual(classify_risk(60), "High")
        self.assertEqual(classify_risk(59), "Medium")
        self.assertEqual(classify_risk(30), "Medium")
        self.assertEqual(classify_risk(29), "Low")
        self.assertEqual(classify_risk(0), "Low")


class TestAlternativeFlights(unittest.TestCase):
    def setUp(self):
        self.original = make_flight("AR101", status="Cancelled")
        self.ar205 = make_flight("AR205", seats=12,
                                 dep=NOW + timedelta(hours=6, minutes=30),
                                 arr=NOW + timedelta(hours=12))
        self.ar307 = make_flight("AR307", seats=8,
                                 dep=NOW + timedelta(hours=10, minutes=15),
                                 arr=NOW + timedelta(hours=15, minutes=45))
        self.full = make_flight("AR400", seats=0)
        self.delayed = make_flight("AR118", status="Delayed", delay=45, seats=5)
        self.other_route = Flight("AR500", "HYD", "JFK",
                                  NOW + timedelta(hours=6),
                                  NOW + timedelta(hours=14),
                                  available_seats=9)

    def test_finds_verified_alternatives(self):
        found = find_alternative_flights(
            self.original,
            [self.ar205, self.ar307, self.full, self.delayed, self.other_route],
            now=NOW)
        self.assertEqual([f.flight_number for f in found], ["AR205", "AR307"])

    def test_excludes_cancelled_and_full_flights(self):
        found = find_alternative_flights(
            self.original, [self.full, self.delayed], now=NOW)
        self.assertEqual(found, [])

    def test_limits_to_five(self):
        many = [make_flight("AR6{:02d}".format(i), seats=5,
                            dep=NOW + timedelta(hours=3 + i),
                            arr=NOW + timedelta(hours=9 + i))
                for i in range(8)]
        found = find_alternative_flights(self.original, many, now=NOW)
        self.assertEqual(len(found), 5)


class TestRebooking(unittest.TestCase):
    def setUp(self):
        self.original = make_flight("AR101", status="Cancelled")
        self.alternative = make_flight("AR205", seats=12,
                                       dep=NOW + timedelta(hours=6, minutes=30),
                                       arr=NOW + timedelta(hours=12))
        self.booking = make_booking(self.original)
        self.booking.status = "Affected"
        self.service = RebookingService()

    def _request(self, consent=True, status="Approved", seats=12):
        self.alternative.available_seats = seats
        return RecoveryRequest("RR-000145", self.booking, self.alternative,
                               passenger_consent=consent, status=status)

    def test_successful_rebook_decrements_seat(self):
        result = self.service.rebook(self._request(), now=NOW)
        self.assertEqual(result, "Passenger successfully rebooked.")
        self.assertEqual(self.alternative.available_seats, 11)
        self.assertEqual(self.booking.flight.flight_number, "AR205")
        self.assertEqual(self.booking.status, "Rebooked")

    def test_request_completed(self):
        request = self._request()
        self.service.rebook(request, now=NOW)
        self.assertEqual(request.status, "Completed")

    def test_second_rebook_is_safe_noop(self):
        request = self._request()
        self.service.rebook(request, now=NOW)
        result = self.service.rebook(request, now=NOW)
        self.assertEqual(result, "Request already completed.")
        self.assertEqual(self.alternative.available_seats, 11)

    def test_missing_consent_rejected(self):
        with self.assertRaises(RebookingError):
            self.service.rebook(self._request(consent=False), now=NOW)
        self.assertEqual(self.alternative.available_seats, 12)

    def test_unapproved_request_rejected(self):
        with self.assertRaises(RebookingError):
            self.service.rebook(self._request(status="Pending"), now=NOW)
        self.assertEqual(self.alternative.available_seats, 12)

    def test_no_seats_rejected(self):
        with self.assertRaises(RebookingError):
            self.service.rebook(self._request(seats=0), now=NOW)

    def test_booking_not_affected_rejected(self):
        self.booking.status = "Confirmed"
        with self.assertRaises(RebookingError):
            self.service.rebook(self._request(), now=NOW)


class TestConnectionModel(unittest.TestCase):
    def test_probability_in_range(self):
        p = missed_connection_probability(75, 90, 2, True, 35)
        self.assertGreater(p, 0.0)
        self.assertLess(p, 1.0)

    def test_example_from_blueprint_scores_above_half(self):
        # 75-min delay, 90-min buffer, moderate weather, terminal change,
        # 35-min historical delay: the blueprint labels this missed.
        p = missed_connection_probability(75, 90, 2, True, 35)
        self.assertGreaterEqual(p, 0.5)

    def test_more_delay_raises_probability(self):
        low = missed_connection_probability(30, 120)
        high = missed_connection_probability(150, 30)
        self.assertGreater(high, low)

    def test_terminal_change_raises_probability(self):
        without = missed_connection_probability(60, 60, 0, False, 0)
        with_change = missed_connection_probability(60, 60, 0, True, 0)
        self.assertGreater(with_change, without)


class TestOptimizer(unittest.TestCase):
    def test_respects_capacity(self):
        original = make_flight("AR101", status="Cancelled")
        flights = [
            make_flight("AR205", seats=12, dep=NOW + timedelta(hours=6),
                        arr=NOW + timedelta(hours=12)),
            make_flight("AR307", seats=8, dep=NOW + timedelta(hours=10),
                        arr=NOW + timedelta(hours=15)),
        ]
        bookings = []
        for i in range(280):
            b = make_booking(original, assistance=(i < 15),
                             connection=None)
            b.risk_score = 100
            bookings.append(b)
        assignments, unassigned = optimize_assignments(
            bookings, flights, original.arrival_time)
        self.assertEqual(len(assignments), 20)
        self.assertEqual(len(unassigned), 260)

    def test_special_assistance_first(self):
        original = make_flight("AR101", status="Cancelled")
        flight = make_flight("AR205", seats=1, dep=NOW + timedelta(hours=6),
                             arr=NOW + timedelta(hours=12))
        needy = make_booking(original, assistance=True)
        needy.risk_score = 100
        plain = make_booking(original)
        plain.risk_score = 100
        assignments, _ = optimize_assignments(
            [plain, needy], [flight], original.arrival_time)
        self.assertEqual(assignments[0][0], needy)


class TestMockApi(unittest.TestCase):
    def test_ar101_cancelled(self):
        api = MockFlightAPI()
        payload = api.get_flight_status_dict("AR101")
        self.assertEqual(payload["status"], "Cancelled")
        self.assertEqual(payload["origin"], "HYD")
        self.assertEqual(payload["destination"], "LHR")

    def test_unknown_flight_raises(self):
        api = MockFlightAPI()
        with self.assertRaises(FlightNotFoundError):
            api.get_flight_status("AR999")


if __name__ == "__main__":
    unittest.main()
