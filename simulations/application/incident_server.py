from http.server import BaseHTTPRequestHandler, HTTPServer
import time


class IncidentHandler(BaseHTTPRequestHandler):

    def do_GET(self):

        status = 200
        message = "Application healthy"

        if self.path == "/error":
            status = 500
            message = "Internal server error"

        elif self.path == "/unavailable":
            status = 503
            message = "Service unavailable"

        elif self.path == "/gateway":
            status = 504
            message = "Gateway timeout"

        elif self.path == "/slow":
            time.sleep(3)
            message = "Slow application response"

        self.send_response(status)
        self.end_headers()
        self.wfile.write(message.encode())


HTTPServer(
    ("127.0.0.1", 8080),
    IncidentHandler
).serve_forever()
