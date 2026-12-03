"""A pretend OpenAI server on your own computer, so we can test without a key."""
import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


class MockOpenAI:
    def __init__(self, text="ok", status=200):
        self.text, self.status, self.requests = text, status, []
        mock = self

        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *args):
                pass

            def do_POST(self):
                body = json.loads(self.rfile.read(int(self.headers["content-length"])))
                mock.requests.append((self.path, body))
                data = ({"error": {"message": "bad key", "type": "invalid_request_error"}}
                        if mock.status != 200 else
                        {"id": "x", "object": "chat.completion", "created": 0,
                         "model": body["model"], "choices": [{
                             "index": 0, "finish_reason": "stop",
                             "message": {"role": "assistant", "content": mock.text}}],
                         "usage": {"prompt_tokens": 11, "completion_tokens": 5,
                                   "total_tokens": 16}})
                self.send_response(mock.status)
                self.send_header("content-type", "application/json")
                self.end_headers()
                self.wfile.write(json.dumps(data).encode())

        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.url = f"http://127.0.0.1:{self.server.server_port}/v1"

    def __enter__(self):
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        return self

    def __exit__(self, *args):
        self.server.shutdown()
        self.server.server_close()
