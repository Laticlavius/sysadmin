import time
from http.server import HTTPServer, BaseHTTPRequestHandler

class Slow(BaseHTTPRequestHandler):
    def do_GET(self):
        time.sleep(5)
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"slow backend\n")

HTTPServer(("127.0.0.1", 8082), Slow).serve_forever()
