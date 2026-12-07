"""Predictive missed-connection model.

A logistic-regression-style scorer: a weighted sum of connection
features passed through a sigmoid, giving a probability between 0
and 1 that a passenger misses an onward connection.

Features: actual delay of the inbound flight, connection buffer in
minutes, weather severity (0 clear, 1 light, 2 moderate, 3 severe),
terminal change (0 or 1) and the route's historical average delay.

Coefficients are illustrative starter values fitted on the synthetic
training data in ai-models/training-data.csv. Split data
chronologically when fitting for real, evaluate precision, recall and
calibration, and never let a probability alone authorise a booking
change.
"""

import math

# Illustrative coefficients (intercept, delay, buffer, weather,
# terminal change, historical delay).
INTERCEPT = -1.5
W_DELAY = 0.025
W_BUFFER = -0.03
W_WEATHER = 0.6
W_TERMINAL_CHANGE = 0.9
W_HISTORICAL_DELAY = 0.01


def sigmoid(z):
    return 1.0 / (1.0 + math.exp(-z))


def missed_connection_probability(delay_minutes, buffer_minutes,
                                  weather_severity=0, terminal_change=False,
                                  historical_delay_minutes=0):
    """Return the estimated probability (0-1) of a missed connection."""
    z = (INTERCEPT
         + W_DELAY * delay_minutes
         + W_BUFFER * buffer_minutes
         + W_WEATHER * weather_severity
         + W_TERMINAL_CHANGE * (1 if terminal_change else 0)
         + W_HISTORICAL_DELAY * historical_delay_minutes)
    return sigmoid(z)


def will_miss_connection(delay_minutes, buffer_minutes,
                         weather_severity=0, terminal_change=False,
                         historical_delay_minutes=0, threshold=0.5):
    """Return True when the estimated probability reaches the threshold."""
    return missed_connection_probability(
        delay_minutes, buffer_minutes, weather_severity,
        terminal_change, historical_delay_minutes) >= threshold
