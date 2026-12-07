# AeroRescue AI

**Autonomous Airline Disruption Management & Intelligent Passenger Recovery**

When a flight is cancelled, hundreds of passengers need help at once: missed connections, scarce alternative seats, hotel questions, refund questions. AeroRescue AI is a Salesforce + Agentforce project that handles that moment in a controlled way. It scores every affected passenger, finds verified alternative flights, lets an agent submit a recovery request with the passenger's consent, and only completes the rebooking after a human approves it. Nothing is invented: the agent only ever shows flights, seats and times that came back from the system.

This is a working prototype built on fictional data. It is not a certified operational aviation platform, and it never makes safety or dispatch decisions.

## The scenario

Flight AR-101, Hyderabad to London, is cancelled. 280 passengers are affected, 85 have onward connections, 40 need accommodation and 15 need special assistance. Two verified alternatives exist: AR205 (12 seats) and AR307 (8 seats).

## What is in this project

| Area | Contents |
|---|---|
| Salesforce DX project | `force-app/` — Apex, trigger, custom objects, Flow, LWC dashboard, permission sets, Named Credential |
| Lightning app + pages | `force-app/` — AeroRescue AI app, Operations Center App Page and Home page, dashboard hero and route-map static resource |
| Agentforce | `agentforce/` — agent instructions, action definitions, test conversations |
| Prompt templates | `prompt-templates/` — sentiment analysis, disruption communication, operations summary |
| Python working model | `aerorescue/` + `demo/` — runs end to end with plain `python3`, standard library only |
| AI models | `ai-models/` — connection-risk logistic regression, passenger optimizer, synthetic training data |
| Integrations | `integrations/mock-flight-api/` — mock flight status server and Postman collection |
| Documentation | `documentation/` — architecture, data model, security design, test strategy |

## Run the working model

No packages to install. Python 3.8+ is enough.

```bash
python3 demo/run_demo.py
```

The demo cancels AR-101, scores all 280 bookings, finds AR205 and AR307, runs the optimizer over the 20 available seats, and rebooks one passenger (DEMO123) onto AR205 — seats move 12 -> 11 and the recovery request becomes Completed.

```bash
python3 -m unittest discover -s tests -v
```

24 tests, covering the risk engine, alternative search, rebooking transactions, the connection model, the optimizer and the mock API.

```bash
python3 ai-models/connection-risk-model.py
python3 ai-models/passenger-optimizer.py
python3 integrations/mock-flight-api/mock_server.py
```

## How it works

1. **Detect** — `FlightDisruptionTrigger` fires when a flight is cancelled or delayed 60+ minutes and enqueues `FlightRecoveryJob`.
2. **Score** — `FlightRiskEngine` gives every booking a deterministic score from 0-100 (cancelled = 100; delay, connection buffer and special assistance add points). Scores of 60+ mark the booking Affected.
3. **Recover** — the Agentforce agent calls `FindAlternativeFlights`, an invocable Apex action that returns only real flights with seats, same route, On Time, within 2 days.
4. **Approve** — the passenger consents, a recovery request is created as Pending, and an authorised employee approves it.
5. **Commit** — `PassengerRebookingService` locks the request, booking and flight rows, decrements the seat and completes the request in one transaction, rolling back on any failure.

## Deploy to a Salesforce Dev org

```bash
sf org login web --alias AeroRescueDev
sf project deploy start --target-org AeroRescueDev
sf apex run test --target-org AeroRescueDev --class-names FlightRiskEngineTest \
  --result-format human --code-coverage --wait 10
```

Then create the Agentforce agents and topics from `agentforce/`, point the `Aviation_API` Named Credential at the mock server or a licensed provider, and open the AeroRescue AI app — the Operations Center page already shows the dashboard, with its hero photo at the top. A Home-page variant of the dashboard is included too; assign it as the default Home page in App Builder if you want it there. Agentforce, Einstein AI, Data Cloud and Experience Cloud availability depends on the org's licences.

## Safety and limits

- All passenger, flight and booking data in this project is fictional.
- The agent never invents flights, prices or policies, and never approves its own requests.
- Seat inventory here is simulated. Real ticketing and seat inventory belong to the airline reservation system.
- Refund and compensation logic must be grounded in approved carrier policy and passenger-rights regulations.
- Keep safety-critical airline decisions outside Agentforce. This system supports passenger assistance only.

## Project layout

```
AeroRescueAI/
  force-app/main/default/
    classes/            FlightRiskEngine, FlightRecoveryJob, FindAlternativeFlights,
                        PassengerRebookingService, AviationAPIService,
                        AeroDashboardController, tests
    triggers/           FlightDisruptionTrigger
    objects/            Flight__c, Booking__c, Disruption__c, Recovery_Request__c
    flows/              Passenger_Disruption_Management
    lwc/aeroDashboard/  Operations Center dashboard (hero banner from static resource)
    flexipages/         AeroRescue Operations Center (App Page), AeroRescue Home
    tabs/               Operations Center Lightning Page Tab
    applications/       AeroRescue AI app
    staticresources/    AeroRescueImages (hero photo + HYD → LHR route map)
    permissionsets/     AeroRescue_Operations, AeroRescue_Agent
    namedCredentials/   Aviation_API
  assets/               hero.png, route-map.png and the scripts that drew them
  agentforce/           agent-instructions.md, action-definitions.md, test-conversations.md
  prompt-templates/     sentiment, disruption communication, operations summary
  aerorescue/           Python working model (risk, alternatives, rebooking, API, models)
  demo/                 run_demo.py
  tests/                test_aerorescue.py
  ai-models/            connection-risk-model.py, passenger-optimizer.py, training-data.csv
  integrations/         mock-flight-api
  documentation/        ARCHITECTURE.md, DataModel.md, SecurityDesign.md, TestStrategy.md
  ui-images/            dashboard, risk scoring, agent chat, rebooking confirmation
  sfdx-project.json
  README.md
```
