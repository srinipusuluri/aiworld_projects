"""Try the whole app on your computer: python deploy/serve.py  ->  http://localhost:8000"""
import os
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "app"))
os.environ.setdefault("BACKEND", "numpy")
import lambda_function  # noqa: E402


class Handler(BaseHTTPRequestHandler):
    def run(self):
        size = min(int(self.headers.get("content-length", 0)), 6_000_000)
        event = {"requestContext": {"http": {"method": self.command}},
                 "rawPath": self.path.split("?")[0],
                 "body": self.rfile.read(size).decode("utf-8", "replace")}
        result = lambda_function.handler(event, None)
        self.send_response(result["statusCode"])
        for name, value in result["headers"].items():
            self.send_header(name, value)
        self.end_headers()
        self.wfile.write(result["body"].encode())

    do_GET = do_POST = do_OPTIONS = run


print("Open http://localhost:8000   (Ctrl+C to stop)")
ThreadingHTTPServer(("127.0.0.1", 8000), Handler).serve_forever()
