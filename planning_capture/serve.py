import json
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer
from socketserver import ThreadingMixIn
from urllib.parse import urlparse

from . import core

ROUTES = {"/baseline": core.baseline, "/compare": core.compare}


class Handler(BaseHTTPRequestHandler):
    timeout = 5

    def do_GET(self):
        fn = ROUTES.get(urlparse(self.path).path)
        if fn is None:
            return self._send(404, {"error": "not found"})
        try:
            self._send(200, fn())
        except (OSError, ValueError) as e:
            self._send(500, {"error": str(e)})

    def _send(self, code, body):
        data = json.dumps(body).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *args):
        pass


class Server(ThreadingMixIn, HTTPServer):
    daemon_threads = True


def main():
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8080
    try:
        srv = Server(("0.0.0.0", port), Handler)
    except OSError as e:
        sys.exit(f"cannot listen on port {port}: {e}")
    srv.serve_forever()


if __name__ == "__main__":
    main()
