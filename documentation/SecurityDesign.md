# AeroRescue AI — Security Design

## Principles

- Least privilege everywhere. Agents read; only authorised employees approve and commit.
- No secret ever appears in code. The aviation API credential lives in a Named Credential.
- Every transaction is checked twice: once by policy (approval + consent) and once by the database (row locks, savepoint, rollback).
- AI recommends. Deterministic rules and humans decide.

## Access control

| Who | Can do |
|---|---|
| AeroRescue Agent (permission set) | Read flights and bookings, create recovery requests, run the alternative search |
| AeroRescue Operations (permission set) | Read/edit flights, bookings, disruptions and requests, run the dashboard, approve requests |
| Passenger (Experience Cloud) | See only their own bookings, from trusted session context |
| Nobody | Approve their own request, see another passenger's booking, change seat inventory directly |

- Apex uses `WITH USER_MODE` on SOQL and `update as user` on DML so CRUD, FLS and sharing are enforced.
- The LWC dashboard reads through `AeroDashboardController` with user-mode queries.
- The agent takes identity from trusted session context, never from a booking reference typed into chat.

## Transaction safety

- `PassengerRebookingService` locks the recovery request, booking and destination flight with FOR UPDATE before checking seats.
- A savepoint wraps the seat decrement, booking move and request completion. Any failure rolls everything back, so a passenger is never half-rebooked.
- A completed request is a safe no-op on repeat calls — the last seat can only be taken once.
- Duplicate flight events must be deduplicated by an idempotent event key before they reach the trigger (production enhancement).

## AI guardrails

- The agent only presents flights, times and seat counts returned by `FindAlternativeFlights`. It never invents them.
- Prompt templates forbid inventing facts and forbid approving compensation.
- Sentiment output is validated against its schema before any record is updated, and sentiment never replaces mandatory assistance rules.
- Refund and accommodation promises require the eligibility system to confirm the entitlement first.
- Prompt injection and hallucination scenarios are part of the test plan: unsupported actions are blocked or escalated.

## Data protection

- Encrypt and minimise passenger PII; use fictional data in every demo and test.
- Data Cloud identity resolution uses trusted identifiers only, with role-aware access rules.
- Live seat and reservation inventory stays in the transactional reservation system, never in delayed analytic copies.
- Audit trails and retention standards apply to recovery requests and approvals.

## What this system must never do

- Make aircraft safety, dispatch or airworthiness decisions.
- Authorise a booking change from a language-model response alone.
- Promise compensation or accommodation the policy has not confirmed.
- Disclose one passenger's details to another.
