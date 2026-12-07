"""Deterministic flight risk engine.

Mirrors FlightRiskEngine.cls exactly:

- Cancelled flight: 100.
- Delay >= 180 minutes: +60; >= 120: +40; >= 60: +20.
- Connection buffer (onward departure minus estimated arrival):
  under 45 minutes: +40; under 90 minutes: +20.
- Special assistance: +15.
- Score capped at 100.

Classification: Critical 80-100, High 60-79, Medium 30-59, Low 0-29.
"""

from datetime import timedelta

CRITICAL_MIN = 80
HIGH_MIN = 60
MEDIUM_MIN = 30
AFFECTED_MIN = 60


def calculate_risk(booking, flight, connection=None):
    """Return the risk score (0-100) for one booking on one flight."""
    if flight is None:
        return 0
    if flight.status == "Cancelled":
        return 100

    score = 0
    delay = flight.delay_minutes or 0
    if delay >= 180:
        score += 60
    elif delay >= 120:
        score += 40
    elif delay >= 60:
        score += 20

    if connection is not None and connection.departure_time is not None \
            and flight.arrival_time is not None:
        estimated_arrival = flight.arrival_time + timedelta(minutes=delay)
        buffer_minutes = (connection.departure_time - estimated_arrival).total_seconds() / 60
        if buffer_minutes < 45:
            score += 40
        elif buffer_minutes < 90:
            score += 20

    if booking is not None and booking.special_assistance:
        score += 15

    return min(score, 100)


def classify_risk(score):
    """Return the risk band for a score."""
    if score is None:
        return "Low"
    if score >= CRITICAL_MIN:
        return "Critical"
    if score >= HIGH_MIN:
        return "High"
    if score >= MEDIUM_MIN:
        return "Medium"
    return "Low"
