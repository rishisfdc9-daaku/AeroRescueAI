/**
 * PassengerRebookingService
 *
 * Transactional rebooking. The request must already be Approved by an
 * authorised employee and the passenger must have consented. FOR UPDATE
 * locks the request, booking and destination flight rows so two
 * concurrent requests cannot take the same last seat. A savepoint makes
 * the seat decrement, booking move and request completion atomic: on any
 * failure nothing is committed.
 *
 * Seat inventory here is simulated. In production the airline
 * reservation system owns authoritative inventory and ticket reissue.
 */
public with sharing class PassengerRebookingService {

    public class RebookingException extends Exception {}

    public static String rebook(Id requestId) {
        Recovery_Request__c req = [
            SELECT Id, Booking__c, Alternative_Flight__c, Status__c,
                   Request_Type__c, Passenger_Consent__c
            FROM Recovery_Request__c
            WHERE Id = :requestId
            WITH USER_MODE
            FOR UPDATE
        ];

        if (req.Status__c == 'Completed') {
            return 'Request already completed.';
        }
        if (req.Status__c != 'Approved' || req.Request_Type__c != 'Rebooking' || req.Passenger_Consent__c != true) {
            throw new RebookingException('Rebooking requires an approved request and passenger consent.');
        }

        Booking__c booking = [
            SELECT Id, Flight__c, Status__c
            FROM Booking__c
            WHERE Id = :req.Booking__c
            WITH USER_MODE
            FOR UPDATE
        ];
        if (booking.Status__c != 'Affected') {
            throw new RebookingException('Booking is not eligible for recovery.');
        }

        Flight__c original = [
            SELECT Id, Origin__c, Destination__c
            FROM Flight__c
            WHERE Id = :booking.Flight__c
            WITH USER_MODE
        ];

        Flight__c alternative = [
            SELECT Id, Origin__c, Destination__c, Available_Seats__c,
                   Departure_Time__c, Status__c
            FROM Flight__c
            WHERE Id = :req.Alternative_Flight__c
            WITH USER_MODE
            FOR UPDATE
        ];

        if (alternative.Id == original.Id
            || alternative.Origin__c != original.Origin__c
            || alternative.Destination__c != original.Destination__c
            || alternative.Status__c != 'On Time'
            || alternative.Departure_Time__c <= System.now()
            || alternative.Available_Seats__c == null
            || alternative.Available_Seats__c <= 0) {
            throw new RebookingException('Alternative flight is no longer eligible.');
        }

        Savepoint sp = Database.setSavepoint();
        try {
            alternative.Available_Seats__c -= 1;
            booking.Flight__c = alternative.Id;
            booking.Status__c = 'Rebooked';
            req.Status__c = 'Completed';

            update as user alternative;
            update as user booking;
            update as user req;
            return 'Passenger successfully rebooked.';
        } catch (Exception e) {
            Database.rollback(sp);
            throw new RebookingException('Rebooking failed. No changes committed.');
        }
    }
}
