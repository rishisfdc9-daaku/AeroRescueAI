/**
 * AeroDashboardController
 *
 * Supplies the aeroDashboard Lightning Web Component with the flights
 * that need attention right now: Delayed and Cancelled, earliest
 * departure first.
 */
public with sharing class AeroDashboardController {

    @AuraEnabled(cacheable=true)
    public static List<Flight__c> getDisruptedFlights() {
        return [
            SELECT Id, Flight_Number__c, Origin__c, Destination__c, Status__c,
                   Delay_Minutes__c, Available_Seats__c, Departure_Time__c
            FROM Flight__c
            WHERE Status__c IN ('Delayed', 'Cancelled')
            WITH USER_MODE
            ORDER BY Departure_Time__c ASC
            LIMIT 200
        ];
    }
}
