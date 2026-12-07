#!/usr/bin/env python3
"""Mock flight API server (standard library only).

Serves the same contract AviationAPIService expects from the
Aviation_API Named Credential, so the integration can be tested end to
end without a licensed provider.

Run:  python3 integrations/mock-flight-api/mock_server.py
Then: curl "http://localhost:8765/flights?flight=AR101"
"""

import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse, parse_qs

FLIGHTS = {
    "AR101": {"flightNumber": "AR101", "origin": "HYD", "destination": "LHR",
              "status": "Cancelled", "reason": "Technical disruption",
              "delayMinutes": 0},
    "AR205": {"flightNumber": "AR205", "origin": "HYD", "destination": "LHR",
              "status": "On Time", "reason": "", "delayMinutes": 0},
    "AR307": {"flightNumber": "AR307", "origin": "HYD", "destination": "LHR",
              "status": "On Time", "reason": "", "delayMinutes": 0},
    "AR118": {"flightNumber": "AR118", "origin": "HYD", "destination": "LHR",
              "status": "Delayed", "reason": "Late inbound aircraft",
              "delayMinutes": 45},
}


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        parsed = urlparse(self.path)
        if parsed.path != "/flights":
            self._send(404, {"error": "Not found"})
            return
        number = parse_qs(parsed.query).get("flight", [None])[0]
        record = FLIGHTS.get(number)
        if record is None:
            self._send(404, {"error": "Unknown flight: {}".format(number)})
            return
        self._send(200, record)

    def _send(self, status, payload):
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    server = HTTPServer(("localhost", 8765), Handler)
    print("Mock flight API listening on http://localhost:8765")
    print("Try: curl \"http://localhost:8765/flights?flight=AR101\"")
    server.serve_forever()
