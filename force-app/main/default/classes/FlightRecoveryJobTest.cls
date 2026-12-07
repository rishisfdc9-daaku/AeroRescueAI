/**
 * FlightRecoveryJobTest
 *
 * Cancelling a flight fires FlightDisruptionTrigger, which enqueues
 * FlightRecoveryJob. After the job runs the booking must be Affected
 * with a risk score of 100.
 */
@IsTest
private class FlightRecoveryJobTest {

    @IsTest
    static void testCancellationMarksBookingsAffected() {
        Contact passenger = new Contact(FirstName = 'Demo', LastName = 'Passenger');
        insert passenger;

        Flight__c flight = new Flight__c(
            Name = 'AR101', Flight_Number__c = 'AR101',
            Origin__c = 'HYD', Destination__c = 'LHR',
            Status__c = 'On Time',
            Departure_Time__c = System.now().addHours(2),
            Arrival_Time__c = System.now().addHours(12),
            Available_Seats__c = 0, Delay_Minutes__c = 0
        );
        insert flight;

        Booking__c booking = new Booking__c(
            PNR__c = 'DEMO123', Passenger__c = passenger.Id,
            Flight__c = flight.Id, Status__c = 'Confirmed',
            Special_Assistance__c = false
        );
        insert booking;

        Test.startTest();
        flight.Status__c = 'Cancelled';
        update flight;
        Test.stopTest();

        Booking__c after = [SELECT Status__c, Risk_Score__c FROM Booking__c WHERE Id = :booking.Id];
        System.assertEquals('Affected', after.Status__c);
        System.assertEquals(100, after.Risk_Score__c);
    }
}
