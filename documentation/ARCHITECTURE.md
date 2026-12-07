# AeroRescue AI — Architecture

## Purpose

When a flight is cancelled or badly delayed, an airline has minutes — not hours — to look after hundreds of passengers. AeroRescue AI gives that work a controlled shape: detect the disruption, score every affected passenger, find verified alternatives, get consent, get human approval, then commit the rebooking in one safe transaction.

## Layers

```
External airline systems
  Flight status, reservation inventory, weather
        |
Integration layer
  REST, Named Credentials, Apex, Platform Events
        |
Salesforce Service Cloud + Data Cloud
  Flights, Bookings, Contacts, Cases, Knowledge, unified profiles
        |
Agentforce + Einstein AI
  Grounded responses, classification, suggestions
        |
Controlled execution
  Approved Apex actions, Flow, approvals, transaction locks
        |
Passenger and operations channels
  Experience Cloud, Omni-Channel, LWC dashboard
```

Authoritative ticketing and seat inventory always stay in the airline reservation system. Salesforce holds a simulated copy for the prototype.

## Components

| Component | Responsibility |
|---|---|
| `FlightDisruptionTrigger` | Detects cancellation or 60+ minute delay, enqueues recovery |
| `FlightRecoveryJob` (Queueable) | Scores bookings on disrupted flights, marks Affected at risk >= 60 |
| `FlightRiskEngine` | Deterministic 0-100 score: cancellation, delay, connection buffer, assistance |
| `FindAlternativeFlights` (invocable) | Returns up to 5 verified alternatives: same route, seats, On Time, within 2 days |
| `PassengerRebookingService` | Approval + consent gated rebooking with row locks and rollback |
| `AviationAPIService` | Outbound status lookup through the `Aviation_API` Named Credential |
| `AeroDashboardController` + `aeroDashboard` LWC | Operations Center: disrupted flights and counts |
| `Passenger_Disruption_Management` Flow | Case creation/update, priority, routing, verified notification |
| Agentforce agents | Recovery agent, passenger agent, operations agent |
| Prompt Builder templates | Sentiment analysis, disruption communication, operations summary |
| Data Cloud | Unified passenger profiles and grounded insights for the agents |
| Python working model | Runnable mirror of the same logic, standard library only |

## End-to-end flow

1. A flight status change arrives (API poll, provider event, or manual update).
2. The trigger checks the change and enqueues the recovery job.
3. The job scores each booking. At 60 or more the booking becomes Affected.
4. The Flow creates or updates a case, sets priority from the risk band, and routes it to Flight Recovery or Special Assistance.
5. The passenger talks to the Agentforce agent, which verifies identity from session context, shows verified alternatives, and takes consent.
6. A recovery request is created as Pending. An authorised employee approves it.
7. The rebooking service locks the rows, decrements the seat, moves the booking, completes the request — or rolls everything back.

## The AR-101 scenario

- AR-101 HYD -> LHR cancelled: 280 passengers, 85 missed connections, 40 need accommodation, 15 need special assistance.
- Verified alternatives: AR205 (12 seats), AR307 (8 seats).
- The optimizer places 20 passengers on the 20 seats by priority; the other 260 are flagged for human follow-up.
- One passenger (DEMO123) is rebooked onto AR205: seats 12 -> 11, request Completed.

## Design choices

- **Deterministic risk, not a black box.** The score is rules anyone can read and audit. Machine learning is used only for the connection probability, and it never authorises a transaction.
- **Agents retrieve, they do not invent.** Every flight, seat and time the agent shows came back from an approved action.
- **Humans approve money and seats.** The agent proposes; an employee approves; the service commits.
- **Async where it is slow.** Scoring runs in a Queueable so a status change never blocks the user. Batch Apex replaces it for large cohorts.
- **Mock first.** The aviation API starts as a local mock with a fixed contract, so the integration can be tested before any provider is licensed.
