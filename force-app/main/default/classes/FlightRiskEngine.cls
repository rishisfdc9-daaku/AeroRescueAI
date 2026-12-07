/**
 * FlightRiskEngine
 *
 * Deterministic passenger risk scoring for disrupted flights.
 * The score is rule based, not trained machine learning: it reflects
 * delay duration, onward connection buffer and special assistance needs.
 * A cancelled flight always scores 100.
 *
 * Classification: Critical 80-100, High 60-79, Medium 30-59, Low 0-29.
 * Bookings scoring 60 or more are treated as affected.
 */
public with sharing class FlightRiskEngine {

    public static Integer calculateRisk(Booking__c booking, Flight__c flight, Flight__c connection) {
        Integer score = 0;
        if (flight == null) {
            return 0;
        }

        // A cancelled flight leaves no usable itinerary.
        if (flight.Status__c == 'Cancelled') {
            return 100;
        }

        Integer delay = flight.Delay_Minutes__c == null ? 0 : flight.Delay_Minutes__c.intValue();
        if (delay >= 180) {
            score += 60;
        } else if (delay >= 120) {
            score += 40;
        } else if (delay >= 60) {
            score += 20;
        }

        // Connection buffer: time between the estimated arrival of this
        // flight and the departure of the onward flight.
        if (connection != null && connection.Departure_Time__c != null && flight.Arrival_Time__c != null) {
            Datetime estimatedArrival = flight.Arrival_Time__c.addMinutes(delay);
            Long connectionMinutes = (connection.Departure_Time__c.getTime() - estimatedArrival.getTime()) / 60000;
            if (connectionMinutes < 45) {
                score += 40;
            } else if (connectionMinutes < 90) {
                score += 20;
            }
        }

        if (booking != null && booking.Special_Assistance__c == true) {
            score += 15;
        }

        return Math.min(score, 100);
    }

    public static String classifyRisk(Integer score) {
        if (score == null) {
            return 'Low';
        }
        if (score >= 80) {
            return 'Critical';
        }
        if (score >= 60) {
            return 'High';
        }
        if (score >= 30) {
            return 'Medium';
        }
        return 'Low';
    }
}
