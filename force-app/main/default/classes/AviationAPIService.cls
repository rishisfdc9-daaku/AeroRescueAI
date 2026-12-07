/**
 * AviationAPIService
 *
 * Outbound flight status lookup through the Aviation_API Named
 * Credential. The credential holds the endpoint and authentication so
 * no secret ever appears in code. The starter contract is a mock:
 * point the credential at the mock endpoint in integrations/ first,
 * then swap it for a licensed provider (Aviationstack, FlightAware
 * AeroAPI or Amadeus). Never use flight number alone as a production
 * unique key, because flight numbers repeat across dates.
 */
public with sharing class AviationAPIService {

    public class AviationException extends Exception {}

    public static String getFlightStatus(String flightNumber) {
        HttpRequest request = new HttpRequest();
        request.setEndpoint('callout:Aviation_API/flights?flight=' + EncodingUtil.urlEncode(flightNumber, 'UTF-8'));
        request.setMethod('GET');
        request.setTimeout(20000);

        HttpResponse response = new Http().send(request);
        if (response.getStatusCode() == 200) {
            return response.getBody();
        }
        throw new AviationException('Flight status service unavailable.');
    }
}
