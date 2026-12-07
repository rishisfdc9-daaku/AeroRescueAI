# AeroRescue AI — Test Strategy

## Apex tests

Run in the org:

```bash
sf apex run test --target-org AeroRescueDev --class-names FlightRiskEngineTest \
  --result-format human --code-coverage --wait 10
```

| Test class | What it proves |
|---|---|
| `FlightRiskEngineTest` | Cancelled flight scores 100; 120-minute delay + tight connection + special assistance scores 95; on-time flight scores 0; classification bands (Critical/High/Medium/Low) |
| `FlightRecoveryJobTest` | Cancelling a flight fires the trigger, runs the job, and marks the booking Affected with risk 100 |
| `PassengerRebookingServiceTest` | Successful rebook moves the booking, decrements seats 12 -> 11, completes the request; a second call is a safe no-op; missing consent and unapproved requests are rejected with no seat change |

## Python tests

Run from the project root:

```bash
python3 -m unittest discover -s tests -v
```

24 tests, all passing. They cover the same logic as the Apex tests plus the alternative search (excludes cancelled, full and wrong-route flights, caps at 5), the connection-risk model (probability in range, rises with delay and terminal change), the optimizer (respects the 20-seat capacity, special assistance first), and the mock API (AR101 cancelled, unknown flight raises).

## Scenario tests

| Scenario | Expected result |
|---|---|
| Cancelled flight | Bookings marked Affected and risk recalculated |
| 180-minute delay | Risk logic executes |
| Tight onward connection | High-risk case flagged |
| Seats available | Trusted alternatives returned |
| No seats | Escalation, no false promise |
| Concurrent requests for the last seat | At most one transaction succeeds |
| Passenger declines offer | No rebooking |
| Duplicate event | No duplicate recovery |
| Aviation API unavailable | Recorded error / retry path |
| Unauthorised passenger | No booking details disclosed |
| Agent hallucination / prompt injection | Unsupported actions blocked or escalated |
| Refund entitlement uncertain | No automatic approval |

## End-to-end proof

```bash
python3 demo/run_demo.py
```

Cancels AR-101, scores all 280 bookings, finds AR205 (12 seats) and AR307 (8 seats), places 20 passengers with the optimizer, and rebooks DEMO123 onto AR205 with seats 12 -> 11 and the request Completed.

In Salesforce, the equivalent proof is the Developer Console script in the blueprint: create the contact, AR101 and AR205, create the booking, cancel AR101, wait for the Queueable, verify Affected + risk 100, create and approve the recovery request, call `PassengerRebookingService.rebook`, and check the same before/after table.

## AI model evaluation

- `ai-models/connection-risk-model.py` fits a logistic regression on the 240-row synthetic training set and reports accuracy, precision, recall and the confusion matrix on a held-out split. Latest run: accuracy 0.812, precision 0.714, recall 0.667.
- Split data chronologically in production to avoid leakage; check calibration and performance by airport and service group before using any probability in a passenger-facing message.

## What is not tested here

- Real airline inventory, ticketing and payment systems — outside this prototype.
- Load testing at full passenger volumes — the Queueable needs Batch Apex for large cohorts.
- Agentforce conversation tests run in Agentforce Builder against `agentforce/test-conversations.md`.
