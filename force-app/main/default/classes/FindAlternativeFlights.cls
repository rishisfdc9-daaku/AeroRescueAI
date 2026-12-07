/**
 * FindAlternativeFlights
 *
 * Invocable Apex registered as an Agentforce action. The agent must only
 * ever present flights that exist in Salesforce with seats available.
 * It never invents routes, seats or flight times.
 *
 * Search rules: same origin and destination as the disrupted flight,
 * seats available, status On Time, departing within the next 2 days,
 * at most 5 options, earliest arrival first.
 */
public with sharing class FindAlternativeFlights {

    public class Request {
        @InvocableVariable(required=true description='Salesforce Id of the disrupted flight')
        public Id flightId;
    }

    public class Response {
        @InvocableVariable
        public Boolean available;
        @InvocableVariable
        public String flightOptions;
    }

    @InvocableMethod(label='Find Alternative Flights' description='Find available replacement flights for a disrupted flight')
    public static List<Response> findFlights(List<Request> requests) {
        Set<Id> ids = new Set<Id>();
        for (Request req : requests) {
            ids.add(req.flightId);
        }

        Map<Id, Flight__c> originals = new Map<Id, Flight__c>([
            SELECT Id, Origin__c, Destination__c
            FROM Flight__c
            WHERE Id IN :ids
            WITH USER_MODE
        ]);

        Set<String> origins = new Set<String>();
        Set<String> destinations = new Set<String>();
        for (Flight__c f : originals.values()) {
            origins.add(f.Origin__c);
            destinations.add(f.Destination__c);
        }

        Datetime cutoff = System.now().addDays(2);
        List<Flight__c> candidates = [
            SELECT Id, Flight_Number__c, Origin__c, Destination__c,
                   Departure_Time__c, Arrival_Time__c, Available_Seats__c
            FROM Flight__c
            WHERE Origin__c IN :origins
              AND Destination__c IN :destinations
              AND Available_Seats__c > 0
              AND Status__c = 'On Time'
              AND Departure_Time__c > :System.now()
              AND Departure_Time__c <= :cutoff
            WITH USER_MODE
            ORDER BY Arrival_Time__c ASC
            LIMIT 200
        ];

        List<Response> results = new List<Response>();
        for (Request req : requests) {
            Response res = new Response();
            Flight__c original = originals.get(req.flightId);
            List<Flight__c> matches = new List<Flight__c>();
            if (original != null) {
                for (Flight__c candidate : candidates) {
                    if (candidate.Id != original.Id
                        && candidate.Origin__c == original.Origin__c
                        && candidate.Destination__c == original.Destination__c) {
                        matches.add(candidate);
                        if (matches.size() == 5) {
                            break;
                        }
                    }
                }
            }
            res.available = !matches.isEmpty();
            res.flightOptions = JSON.serialize(matches);
            results.add(res);
        }
        return results;
    }
}
