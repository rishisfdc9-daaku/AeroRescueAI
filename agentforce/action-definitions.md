# AeroRescue Action Definitions

All actions run against verified Salesforce records. The agent must never present data that did not come back from one of these actions.

## Topics

| Topic | Purpose |
|---|---|
| Flight Status | Current status of a flight and its bookings |
| Flight Recovery | Find alternatives and create recovery requests |
| Booking Management | Booking details, changes and status |
| Refund Management | Eligibility checks and refund requests |
| Accommodation | Hotel and meal eligibility for disrupted passengers |
| Human Escalation | Hand over to a service agent with full context |

## Actions

| Action | Type | Input | Output | Approval |
|---|---|---|---|---|
| Get Passenger Booking | Flow | Booking Id from session | Booking, flight, risk score | No |
| Check Flight Status | Flow | Flight Id | Status, delay, seats | No |
| Find Alternative Flights | Apex (FindAlternativeFlights) | Disrupted flight Id | Up to 5 verified alternatives | No |
| Create Recovery Request | Flow | Booking Id, alternative flight Id, consent | Recovery request, Pending | No |
| Evaluate Refund Eligibility | Flow | Booking Id | Eligibility result from policy | No |
| Generate Passenger Response | Prompt template | Passenger, flight, recovery details | Draft message under 150 words | No |
| Escalate to Human Agent | Flow / Omni-Channel | Case Id, summary | Queue assignment | No |
| Rebook Passenger | Apex (PassengerRebookingService) | Recovery request Id | Rebooked booking, seat decrement | Yes — authorised employee only |

## Rules

- Rebooking is approval-gated. The agent creates the request; a human approves it; the service commits it.
- Inputs come from trusted session context, not from free text typed by the passenger.
- Every action output is shown to the passenger only after it has been returned by the system.
