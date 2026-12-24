from http.server import BaseHTTPRequestHandler, HTTPServer
import json, os, time

START_TIME = time.time()

class PulseHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/health":
            self._send(200, {"status": "ok", "uptime_sec": round(time.time() - START_TIME, 2)})
        elif self.path == "/":
            self._send(200, {"service": "PulseNode", "host": os.uname().nodename})
        else:
            self._send(404, {"error": "not found"})

    def _send(self, code, payload):
        body = json.dumps(payload).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

if __name__ == "__main__":
    HTTPServer(("0.0.0.0", 8080), PulseHandler).serve_forever()
