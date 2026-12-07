"""In-memory data model for the AeroRescue working model.

Mirrors the Salesforce custom objects Flight__c, Booking__c and
Recovery_Request__c. Each booking is one passenger seat. All records
are fictional and generated for the demo.
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional


@dataclass
class Flight:
    flight_number: str
    origin: str
    destination: str
    departure_time: datetime
    arrival_time: datetime
    status: str = "On Time"          # On Time, Delayed, Cancelled, Departed, Arrived
    delay_minutes: int = 0
    available_seats: int = 0
    disruption_reason: str = ""


@dataclass
class Booking:
    pnr: str
    passenger_name: str
    flight: Flight
    status: str = "Confirmed"       # Confirmed, Affected, Rebooked, Refunded
    connecting_flight: Optional[Flight] = None
    special_assistance: bool = False
    needs_accommodation: bool = False
    risk_score: int = 0
    cabin_class: str = "Economy"
    ticket_price: float = 0.0


@dataclass
class RecoveryRequest:
    request_id: str
    booking: Booking
    alternative_flight: Flight
    request_type: str = "Rebooking"  # Rebooking, Refund, Accommodation, Special Assistance
    status: str = "Pending"          # Pending, Approved, Completed, Rejected
    passenger_consent: bool = False
    ai_recommendation: str = ""
