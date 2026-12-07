"""Transactional rebooking service.

Mirrors PassengerRebookingService.cls. The request must already be
Approved by an authorised employee and the passenger must have
consented. A per-flight lock stands in for the Apex FOR UPDATE row
locks so two concurrent requests cannot take the same last seat.
The seat decrement, booking move and request completion are applied
together; on any failure nothing is committed.

Seat inventory here is simulated. In production the airline
reservation system owns authoritative inventory and ticket reissue.
"""

import threading
from datetime import datetime


class RebookingError(Exception):
    pass


class RebookingService:
    def __init__(self):
        self._locks = {}
        self._locks_guard = threading.Lock()

    def _lock_for(self, flight_number):
        with self._locks_guard:
            return self._locks.setdefault(flight_number, threading.Lock())

    def rebook(self, request, now=None):
        """Commit an approved, consented recovery request. Returns a message."""
        now = now or datetime.now()
        if request.status == "Completed":
            return "Request already completed."
        if (request.status != "Approved"
                or request.request_type != "Rebooking"
                or not request.passenger_consent):
            raise RebookingError(
                "Rebooking requires an approved request and passenger consent.")

        booking = request.booking
        if booking.status != "Affected":
            raise RebookingError("Booking is not eligible for recovery.")

        original = booking.flight
        alternative = request.alternative_flight
        if (alternative.flight_number == original.flight_number
                or alternative.origin != original.origin
                or alternative.destination != original.destination
                or alternative.status != "On Time"
                or alternative.departure_time <= now
                or alternative.available_seats <= 0):
            raise RebookingError("Alternative flight is no longer eligible.")

        lock = self._lock_for(alternative.flight_number)
        with lock:
            # Re-check seats inside the lock: the last seat can only go once.
            if alternative.available_seats <= 0:
                raise RebookingError("Alternative flight is no longer eligible.")
            old_seats = alternative.available_seats
            old_flight = booking.flight
            old_booking_status = booking.status
            old_request_status = request.status
            try:
                alternative.available_seats -= 1
                booking.flight = alternative
                booking.status = "Rebooked"
                request.status = "Completed"
            except Exception:
                alternative.available_seats = old_seats
                booking.flight = old_flight
                booking.status = old_booking_status
                request.status = old_request_status
                raise RebookingError("Rebooking failed. No changes committed.")
        return "Passenger successfully rebooked."
