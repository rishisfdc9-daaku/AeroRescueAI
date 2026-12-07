/**
 * PassengerRebookingServiceTest
 *
 * Verifies the transactional guarantees of rebooking: a successful
 * rebook moves the booking, decrements the alternative flight by one
 * seat and completes the request; a second call is a safe no-op; a
 * request without passenger consent is rejected and nothing changes.
 */
@IsTest
private class PassengerRebookingServiceTest {

    private static Map<String, SObject> seedData(Boolean consent, String requestStatus) {
        Contact passenger = new Contact(FirstName = 'Demo', LastName = 'Passenger');
        insert passenger;

        Flight__c original = new Flight__c(
            Name = 'AR101', Flight_Number__c = 'AR101',
            Origin__c = 'HYD', Destination__c = 'LHR',
            Status__c = 'Cancelled',
            Departure_Time__c = System.now().addHours(2),
            Arrival_Time__c = System.now().addHours(12),
            Available_Seats__c = 0, Delay_Minutes__c = 0
        );
        insert original;

        Flight__c alternative = new Flight__c(
            Name = 'AR205', Flight_Number__c = 'AR205',
            Origin__c = 'HYD', Destination__c = 'LHR',
            Status__c = 'On Time',
            Departure_Time__c = System.now().addHours(6),
            Arrival_Time__c = System.now().addHours(16),
            Available_Seats__c = 12, Delay_Minutes__c = 0
        );
        insert alternative;

        Booking__c booking = new Booking__c(
            PNR__c = 'DEMO123', Passenger__c = passenger.Id,
            Flight__c = original.Id, Status__c = 'Affected',
            Special_Assistance__c = false
        );
        insert booking;

        Recovery_Request__c req = new Recovery_Request__c(
            Booking__c = booking.Id, Alternative_Flight__c = alternative.Id,
            Request_Type__c = 'Rebooking', Status__c = requestStatus,
            Passenger_Consent__c = consent
        );
        insert req;

        return new Map<String, SObject>{
            'booking' => booking,
            'alternative' => alternative,
            'request' => req
        };
    }

    @IsTest
    static void testSuccessfulRebook() {
        Map<String, SObject> data = seedData(true, 'Approved');
        Recovery_Request__c req = (Recovery_Request__c) data.get('request');

        Test.startTest();
        String result = PassengerRebookingService.rebook(req.Id);
        Test.stopTest();

        System.assertEquals('Passenger successfully rebooked.', result);
        Booking__c booking = [SELECT Flight__c, Status__c FROM Booking__c WHERE Id = :((Booking__c) data.get('booking')).Id];
        Flight__c alternative = [SELECT Available_Seats__c FROM Flight__c WHERE Id = :((Flight__c) data.get('alternative')).Id];
        Recovery_Request__c done = [SELECT Status__c FROM Recovery_Request__c WHERE Id = :req.Id];
        System.assertEquals('Rebooked', booking.Status__c);
        System.assertEquals(((Flight__c) data.get('alternative')).Id, booking.Flight__c);
        System.assertEquals(11, alternative.Available_Seats__c);
        System.assertEquals('Completed', done.Status__c);
    }

    @IsTest
    static void testAlreadyCompletedIsSafeNoOp() {
        Map<String, SObject> data = seedData(true, 'Approved');
        Recovery_Request__c req = (Recovery_Request__c) data.get('request');
        PassengerRebookingService.rebook(req.Id);
        String result = PassengerRebookingService.rebook(req.Id);
        System.assertEquals('Request already completed.', result);
        Flight__c alternative = [SELECT Available_Seats__c FROM Flight__c WHERE Id = :((Flight__c) data.get('alternative')).Id];
        System.assertEquals(11, alternative.Available_Seats__c);
    }

    @IsTest
    static void testMissingConsentRejected() {
        Map<String, SObject> data = seedData(false, 'Approved');
        Recovery_Request__c req = (Recovery_Request__c) data.get('request');
        Boolean thrown = false;
        try {
            PassengerRebookingService.rebook(req.Id);
        } catch (PassengerRebookingService.RebookingException e) {
            thrown = true;
        }
        System.assert(thrown, 'Rebooking without consent must be rejected.');
        Flight__c alternative = [SELECT Available_Seats__c FROM Flight__c WHERE Id = :((Flight__c) data.get('alternative')).Id];
        System.assertEquals(12, alternative.Available_Seats__c);
    }
}
