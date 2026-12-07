import { LightningElement, wire } from 'lwc';
import getDisruptedFlights from '@salesforce/apex/AeroDashboardController.getDisruptedFlights';
import { refreshApex } from '@salesforce/apex';
import aeroRescueImages from '@salesforce/resourceUrl/AeroRescueImages';

const COLUMNS = [
    { label: 'Flight', fieldName: 'Flight_Number__c' },
    { label: 'Origin', fieldName: 'Origin__c' },
    { label: 'Destination', fieldName: 'Destination__c' },
    { label: 'Status', fieldName: 'Status__c' },
    { label: 'Delay (Minutes)', fieldName: 'Delay_Minutes__c', type: 'number' },
    { label: 'Available Seats', fieldName: 'Available_Seats__c', type: 'number' }
];

export default class AeroDashboard extends LightningElement {
    columns = COLUMNS;
    flights = [];
    error;
    wiredResult;

    @wire(getDisruptedFlights)
    wiredFlights(result) {
        this.wiredResult = result;
        if (result.data) {
            this.flights = result.data;
            this.error = undefined;
        } else if (result.error) {
            this.error = 'Unable to retrieve flights.';
            this.flights = [];
        }
    }

    get heroUrl() {
        return aeroRescueImages + '/hero.png';
    }

    get disruptedCount() {
        return this.flights.length;
    }

    get cancelledCount() {
        return this.flights.filter((f) => f.Status__c === 'Cancelled').length;
    }

    get delayedCount() {
        return this.flights.filter((f) => f.Status__c === 'Delayed').length;
    }

    async handleRefresh() {
        await refreshApex(this.wiredResult);
    }
}
