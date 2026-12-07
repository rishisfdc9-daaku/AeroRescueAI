/**
 * FlightRecoveryJob
 *
 * Queueable processor started by FlightDisruptionTrigger. It scores every
 * confirmed or affected booking on the disrupted flights and marks a
 * booking Affected when its risk score reaches 60. For large passenger
 * cohorts this should be replaced by Batch Apex.
 */
public with sharing class FlightRecoveryJob implements Queueable {

    private Set<Id> flightIds;

    public FlightRecoveryJob(Set<Id> flightIds) {
        this.flightIds = flightIds;
    }

    public void execute(QueueableContext context) {
        List<Booking__c> bookings = [
            SELECT Id, Flight__c, Status__c, Risk_Score__c, Special_Assistance__c,
                   Flight__r.Status__c, Flight__r.Delay_Minutes__c, Flight__r.Arrival_Time__c,
                   Connecting_Flight__c, Connecting_Flight__r.Departure_Time__c
            FROM Booking__c
            WHERE Flight__c IN :flightIds
              AND Status__c IN ('Confirmed', 'Affected')
            WITH USER_MODE
        ];

        for (Booking__c booking : bookings) {
            Integer risk = FlightRiskEngine.calculateRisk(booking, booking.Flight__r, booking.Connecting_Flight__r);
            booking.Risk_Score__c = risk;
            booking.Status__c = risk >= 60 ? 'Affected' : 'Confirmed';
        }

        if (!bookings.isEmpty()) {
            update as user bookings;
        }
    }
}
