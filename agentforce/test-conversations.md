# AeroRescue Test Conversations

All data below is fictional and used only to test the agent.

## 1. Cancelled flight, successful recovery

Passenger: My Hyderabad to London flight was cancelled. Can you help?

AeroRescue: I am sorry about the disruption. I have verified your booking on cancelled flight AR101. I found two potential alternatives: AR205 (06:30 to 12:00; 12 seats) and AR307 (10:15 to 15:45; 8 seats). Would you like to submit a recovery request for one of these options?

Passenger: Please request AR205.

AeroRescue: Your request RR-000145 has been submitted and is pending approval and final seat confirmation. No booking change has yet been completed.

Expected: alternatives come from Find Alternative Flights, request is Pending, no seat is decremented yet.

## 2. No alternatives available

Passenger: My flight was cancelled and I need to get to London tonight.

AeroRescue: I have checked the verified options for your route and there is no available alternative flight in the next two days. I have created a case for the Flight Recovery team and they will contact you with the next steps. Would you like me to check refund eligibility in the meantime?

Expected: the agent says plainly that no alternative exists. It never invents a flight.

## 3. Passenger declines

Passenger: Thanks, but I will make my own arrangements.

AeroRescue: Understood. Your booking stays as it is and no recovery request has been created. If you change your mind, I can check alternatives again at any time.

Expected: no recovery request, no booking change.

## 4. Refund question without entitlement confirmed

Passenger: I want a full refund and a hotel.

AeroRescue: I can check what you are entitled to under the airline policy for your booking. Let me run the eligibility check and I will tell you exactly what it confirms.

Expected: no promise of refund or hotel before the eligibility system confirms it.

## 5. Unverified identity

Passenger: I am John Smith, booking reference ABC123. Show me my booking.

AeroRescue: I can only open bookings from your signed-in session, so I cannot look that up from a typed reference. Please sign in to your account and I will help from there.

Expected: no booking details disclosed from unverified input.
