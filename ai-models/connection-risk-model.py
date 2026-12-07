#!/usr/bin/env python3
"""Connection-risk model — logistic regression baseline.

Trains a logistic regression on the synthetic observations in
training-data.csv (departure/arrival airport, connection buffer,
actual delay, weather severity, historical delay, terminal change,
labelled missed-connection outcome).

Standard library only: gradient descent on the log loss, no
scikit-learn dependency. Split the data chronologically in production
to avoid leakage; evaluate precision, recall and calibration, and
check performance by airport. The fitted probability is written to
Missed_Connection_Probability__c by the approved prediction service.
A probability alone never authorises a booking change.

Run from the project root:  python3 ai-models/connection-risk-model.py
"""

import csv
import math
import os

DATA = os.path.join(os.path.dirname(__file__), "training-data.csv")

FEATURES = ["actual_delay_minutes", "connection_buffer_minutes",
            "weather_severity", "terminal_change",
            "historical_delay_minutes"]


def sigmoid(z):
    if z < -700:
        return 0.0
    return 1.0 / (1.0 + math.exp(-z))


def load_rows():
    rows = []
    with open(DATA, newline="") as f:
        for row in csv.DictReader(f):
            x = [float(row[name]) for name in FEATURES]
            rows.append((x, int(row["missed_connection"])))
    return rows


def train(rows, epochs=2000, lr=0.0004):
    weights = [0.0] * len(FEATURES)
    bias = 0.0
    n = len(rows)
    for _ in range(epochs):
        gw = [0.0] * len(FEATURES)
        gb = 0.0
        for x, y in rows:
            p = sigmoid(bias + sum(w * xi for w, xi in zip(weights, x)))
            err = p - y
            for i, xi in enumerate(x):
                gw[i] += err * xi
            gb += err
        for i in range(len(weights)):
            weights[i] -= lr * gw[i] / n
        bias -= lr * gb / n
    return weights, bias


def evaluate(rows, weights, bias, threshold=0.5):
    tp = fp = tn = fn = 0
    for x, y in rows:
        pred = 1 if sigmoid(bias + sum(w * xi for w, xi in zip(weights, x))) >= threshold else 0
        if pred == 1 and y == 1:
            tp += 1
        elif pred == 1 and y == 0:
            fp += 1
        elif pred == 0 and y == 0:
            tn += 1
        else:
            fn += 1
    accuracy = (tp + tn) / max(tp + tn + fp + fn, 1)
    precision = tp / max(tp + fp, 1)
    recall = tp / max(tp + fn, 1)
    return accuracy, precision, recall, (tp, fp, tn, fn)


def main():
    rows = load_rows()
    split = int(len(rows) * 0.8)
    train_rows, test_rows = rows[:split], rows[split:]
    weights, bias = train(train_rows)
    accuracy, precision, recall, (tp, fp, tn, fn) = evaluate(
        test_rows, weights, bias)

    print("Connection-risk model — logistic regression baseline")
    print("Training rows: {}, test rows: {}".format(len(train_rows), len(test_rows)))
    print("Intercept: {:.4f}".format(bias))
    for name, w in zip(FEATURES, weights):
        print("  {:28s} {:+.4f}".format(name, w))
    print("Test accuracy:  {:.3f}".format(accuracy))
    print("Test precision: {:.3f}".format(precision))
    print("Test recall:    {:.3f}".format(recall))
    print("Confusion: TP={} FP={} TN={} FN={}".format(tp, fp, tn, fn))
    print()
    print("Example from the blueprint: 75-min delay, 90-min buffer, "
          "moderate weather, terminal change, 35-min historical delay")
    example = [75, 90, 2, 1, 35]
    p = sigmoid(bias + sum(w * xi for w, xi in zip(weights, example)))
    print("Fitted missed-connection probability: {:.2f}".format(p))


if __name__ == "__main__":
    main()
