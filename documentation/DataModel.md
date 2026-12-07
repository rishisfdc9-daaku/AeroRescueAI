# AeroRescue AI — Data Model

All data in this project is fictional. Each `Booking__c` is one passenger seat.

## Relationships

```
Contact (1) ──< Booking__c (many)
Flight__c (1) ──< Booking__c (many)
Flight__c (1) ──< Disruption__c (many)
Booking__c (1) ──< Recovery_Request__c (many)
Booking__c (1) ──< Case (many, via Booking__c lookup)
```

## Flight__c

Text record name (flight number, e.g. AR101).

| Field | Type | Notes |
|---|---|---|
| Flight_Number__c | Text(20) | Required. Not a unique key in production — flight numbers repeat across dates |
| Origin__c | Text(3) | IATA code, e.g. HYD |
| Destination__c | Text(3) | IATA code, e.g. LHR |
| Departure_Time__c | Date/Time | Scheduled departure |
| Arrival_Time__c | Date/Time | Scheduled arrival |
| Status__c | Picklist | On Time, Delayed, Cancelled, Departed, Arrived |
| Delay_Minutes__c | Number(6,0) | Observed delay |
| Available_Seats__c | Number(6,0) | Simulated inventory only |
| Disruption_Reason__c | Text(255) | e.g. Technical disruption |

## Booking__c

Auto-number record name.

| Field | Type | Notes |
|---|---|---|
| PNR__c | Text(20) | Required passenger name record |
| Passenger__c | Lookup(Contact) | The passenger |
| Flight__c | Lookup(Flight__c) | Booked flight |
| Status__c | Picklist | Confirmed, Affected, Rebooked, Refunded |
| Connecting_Flight__c | Lookup(Flight__c) | Onward flight, if any |
| Special_Assistance__c | Checkbox | Accessibility or assistance needs |
| Risk_Score__c | Number(3,0) | 0-100, set by the recovery job |
| Cabin_Class__c | Picklist | Economy, Premium Economy, Business, First |
| Ticket_Price__c | Currency | For recovery cost estimates |

## Disruption__c

Auto-number record name.

| Field | Type | Notes |
|---|---|---|
| Flight__c | Lookup(Flight__c) | Disrupted flight |
| Reason__c | Text(255) | Cause of the disruption |
| Severity__c | Picklist | Low, Medium, High, Critical |
| Affected_Passengers__c | Number | Passengers on the flight |
| Recovery_Status__c | Picklist | Detected, In Progress, Recovering, Resolved |
| Detected_At__c | Date/Time | When the disruption was detected |

## Recovery_Request__c

Auto-number record name.

| Field | Type | Notes |
|---|---|---|
| Booking__c | Lookup(Booking__c) | Booking being recovered |
| Alternative_Flight__c | Lookup(Flight__c) | Verified alternative |
| Request_Type__c | Picklist | Rebooking, Refund, Accommodation, Special Assistance |
| Status__c | Picklist | Pending, Approved, Completed, Rejected |
| Passenger_Consent__c | Checkbox | Explicit consent, required before approval |
| AI_Recommendation__c | Long Text Area | What the agent recommended and why |

## Case

Standard Case with a custom `Booking__c` lookup. Created or updated by the Passenger_Disruption_Management Flow when a booking becomes Affected. Priority comes from the deterministic risk band, never from sentiment alone.
