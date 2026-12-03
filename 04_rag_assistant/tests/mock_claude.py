"""A pretend Claude server on your own computer, so we can test without a key."""
import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


class MockClaude:
    def __init__(self, text="Hello from the pretend server.", stop="end_turn", status=200):
        self.text, self.stop, self.status = text, stop, status
        self.requests = []                       # what the client sent us
        mock = self

        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *args):
                pass

            def do_POST(self):
                body = json.loads(self.rfile.read(int(self.headers["content-length"])))
                mock.requests.append(body)
                if mock.status != 200:
                    self.send({"type": "error", "error": {
                        "type": "authentication_error", "message": "bad key"}}, mock.status)
                elif body.get("stream"):
                    self.send_events()
                else:
                    self.send(mock.message([{"type": "text", "text": mock.text}], mock.stop))

            def send(self, data, status=200):
                self.send_response(status)
                self.send_header("content-type", "application/json")
                self.end_headers()
                self.wfile.write(json.dumps(data).encode())

            def send_events(self):
                self.send_response(200)
                self.send_header("content-type", "text/event-stream")
                self.end_headers()
                events = [{"type": "message_start", "message": mock.message([], None)},
                          {"type": "content_block_start", "index": 0,
                           "content_block": {"type": "text", "text": ""}}]
                events += [{"type": "content_block_delta", "index": 0,
                            "delta": {"type": "text_delta", "text": word + " "}}
                           for word in mock.text.split()]
                events += [{"type": "content_block_stop", "index": 0},
                           {"type": "message_delta", "usage": {"output_tokens": 9},
                            "delta": {"stop_reason": mock.stop, "stop_sequence": None}},
                           {"type": "message_stop"}]
                for e in events:
                    self.wfile.write(f"event: {e['type']}\ndata: {json.dumps(e)}\n\n".encode())

        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.url = f"http://127.0.0.1:{self.server.server_port}"

    def message(self, content, stop):
        return {"id": "msg_test", "type": "message", "role": "assistant",
                "model": "claude-opus-5-5", "content": content, "stop_reason": stop,
                "stop_sequence": None, "usage": {"input_tokens": 12, "output_tokens": 1}}

    def __enter__(self):
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        return self

    def __exit__(self, *args):
        self.server.shutdown()
        self.server.server_close()
