"""Team expenses web server. Standard library only.

Run: python3 server.py --port 8080
"""

import argparse
import json
from dataclasses import asdict
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from expenses import Store, totals_by_category

STATIC = Path(__file__).parent / "static"
FIELDS = ("date", "person", "category", "amount", "note")


def make_handler(store):
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            if self.path == "/":
                self._send(200, "text/html; charset=utf-8", (STATIC / "index.html").read_bytes())
            elif self.path == "/api/expenses":
                expenses = store.load()
                self._json(200, {
                    "expenses": [asdict(e) for e in expenses],
                    "totals": totals_by_category(expenses),
                })
            else:
                self._json(404, {"error": "not found"})

        def do_POST(self):
            if self.path != "/api/expenses":
                return self._json(404, {"error": "not found"})
            try:
                length = int(self.headers.get("Content-Length", 0))
                body = json.loads(self.rfile.read(length) or b"{}")
                if not isinstance(body, dict):
                    raise ValueError("body must be a JSON object")
                expense = store.add(**{k: body[k] for k in FIELDS if k in body})
            except (ValueError, TypeError) as err:
                return self._json(400, {"error": str(err)})
            self._json(201, asdict(expense))

        def _json(self, status, payload):
            self._send(status, "application/json", json.dumps(payload).encode())

        def _send(self, status, content_type, body):
            self.send_response(status)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

    return Handler


def main():
    parser = argparse.ArgumentParser(description="Team expenses web server")
    parser.add_argument("--port", type=int, default=8080)
    parser.add_argument("--data", default="data/expenses.json")
    args = parser.parse_args()
    server = ThreadingHTTPServer(("127.0.0.1", args.port), make_handler(Store(args.data)))
    print(f"Team expenses on http://127.0.0.1:{args.port}")
    server.serve_forever()


if __name__ == "__main__":
    main()
