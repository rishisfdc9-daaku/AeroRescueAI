/**
 * FlightRiskEngineTest
 *
 * Covers the three anchor cases of the deterministic risk score:
 * a cancelled flight scores 100, a 120-minute delay with a tight
 * onward connection and special assistance scores 95, and an
 * on-time flight with no connection and no assistance scores 0.
 */
@IsTest
private class FlightRiskEngineTest {

    @IsTest
    static void testCancelledFlight() {
        Flight__c flight = new Flight__c(
            Status__c = 'Cancelled',
            Delay_Minutes__c = 0
        );
        Booking__c booking = new Booking__c(
            Special_Assistance__c = false
        );
        Integer score = FlightRiskEngine.calculateRisk(booking, flight, null);
        System.assertEquals(100, score);
        System.assertEquals('Critical', FlightRiskEngine.classifyRisk(score));
    }

    @IsTest
    static void testDelayedConnection() {
        // Delay 120 -> +40. Connection departs 90 minutes after the
        // scheduled arrival, so against the estimated arrival
        // (arrival + 120 minutes) the buffer is -30 minutes -> +40.
        // Special assistance -> +15. Total 95.
        Datetime arrival = System.now().addHours(2);
        Flight__c flight = new Flight__c(
            Status__c = 'Delayed',
            Delay_Minutes__c = 120,
            Arrival_Time__c = arrival
        );
        Flight__c connection = new Flight__c(
            Departure_Time__c = arrival.addMinutes(90)
        );
        Booking__c booking = new Booking__c(
            Special_Assistance__c = true
        );
        Integer score = FlightRiskEngine.calculateRisk(booking, flight, connection);
        System.assertEquals(95, score);
        System.assertEquals('Critical', FlightRiskEngine.classifyRisk(score));
    }

    @IsTest
    static void testOnTimeFlight() {
        Flight__c flight = new Flight__c(
            Status__c = 'On Time',
            Delay_Minutes__c = 0
        );
        Booking__c booking = new Booking__c(
            Special_Assistance__c = false
        );
        Integer score = FlightRiskEngine.calculateRisk(booking, flight, null);
        System.assertEquals(0, score);
        System.assertEquals('Low', FlightRiskEngine.classifyRisk(score));
    }

    @IsTest
    static void testClassificationBoundaries() {
        System.assertEquals('High', FlightRiskEngine.classifyRisk(60));
        System.assertEquals('High', FlightRiskEngine.classifyRisk(79));
        System.assertEquals('Medium', FlightRiskEngine.classifyRisk(30));
        System.assertEquals('Medium', FlightRiskEngine.classifyRisk(59));
        System.assertEquals('Low', FlightRiskEngine.classifyRisk(29));
    }
}
