import json
import math
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, urlparse
from src.calculator import add


def parse_number(text):
    try:
        value = int(text)
    except ValueError:
        value = float(text)
    if isinstance(value, float) and not math.isfinite(value):
        raise ValueError("number is not finite")
    return value


def handle_request(raw_path):
    url = urlparse(raw_path)
    if url.path == "/health":
        return 200, {"status": "ok"}
    if url.path == "/add":
        query = parse_qs(url.query)
        try:
            a = parse_number(query["a"][0])
            b = parse_number(query["b"][0])
        except (KeyError, ValueError):
            return 400, {"error": "a and b must be numbers"}
        return 200, {"result": add(a, b)}
    return 404, {"error": "not found"}


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        status, payload = handle_request(self.path)
        body = json.dumps(payload, separators=(",", ":")).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def run(port=8080):
    HTTPServer(("0.0.0.0", port), Handler).serve_forever()


if __name__ == "__main__":
    run()
