/**
 * FlightDisruptionTrigger
 *
 * Fires when a flight becomes Cancelled, or becomes Delayed with a delay
 * of 60 minutes or more. Collects the disrupted flight ids and hands
 * them to FlightRecoveryJob for asynchronous risk scoring.
 */
trigger FlightDisruptionTrigger on Flight__c (after update) {
    Set<Id> disruptedFlightIds = new Set<Id>();

    for (Flight__c flight : Trigger.new) {
        Flight__c previous = Trigger.oldMap.get(flight.Id);
        Boolean statusChanged = flight.Status__c != previous.Status__c;
        Boolean delayChanged = flight.Delay_Minutes__c != previous.Delay_Minutes__c;
        Boolean disrupted = flight.Status__c == 'Cancelled'
            || (flight.Status__c == 'Delayed'
                && flight.Delay_Minutes__c != null
                && flight.Delay_Minutes__c >= 60);

        if (disrupted && (statusChanged || delayChanged)) {
            disruptedFlightIds.add(flight.Id);
        }
    }

    if (!disruptedFlightIds.isEmpty()) {
        System.enqueueJob(new FlightRecoveryJob(disruptedFlightIds));
    }
}
