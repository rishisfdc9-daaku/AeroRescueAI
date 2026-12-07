"""AeroRescue AI — Python working model.

A runnable, standard-library-only model of the Salesforce design:
deterministic risk scoring, alternative flight search, transactional
rebooking, a mock flight API, a connection-risk model and a greedy
passenger optimizer. All data is fictional and generated in memory.
"""

from .risk_engine import calculate_risk, classify_risk
from .models import Flight, Booking, RecoveryRequest
from .mock_api import MockFlightAPI, FlightNotFoundError
from .alternatives import find_alternative_flights
from .rebooking import RebookingService, RebookingError
from .connection_model import missed_connection_probability
from .optimizer import optimize_assignments

__all__ = [
    "calculate_risk",
    "classify_risk",
    "Flight",
    "Booking",
    "RecoveryRequest",
    "MockFlightAPI",
    "FlightNotFoundError",
    "find_alternative_flights",
    "RebookingService",
    "RebookingError",
    "missed_connection_probability",
    "optimize_assignments",
]
