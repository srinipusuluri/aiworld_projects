"""Call a live deployment the way a stranger on the internet would."""
import base64
import json
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

base, samples = sys.argv[1], Path(sys.argv[2])


def call(path, data=None):
    request = urllib.request.Request(
        base + path, data=data, headers={"content-type": "application/json"})
    began = time.perf_counter()
    try:
        with urllib.request.urlopen(request, timeout=130) as response:
            status, body = response.status, response.read()
    except urllib.error.HTTPError as error:
        status, body = error.code, error.read()
    return status, body, (time.perf_counter() - began) * 1000


failures = 0


def check(name, good, detail):
    global failures
    failures += not good
    print(f"{'PASS' if good else 'FAIL'}  {name:<14} {detail}")


status, body, ms = call("/health")
check("health", status == 200, f"{body.decode()}  [{ms:.0f} ms]")
status, body, ms = call("/")
check("web page", status == 200 and b"<canvas" in body, f"{len(body)} bytes  [{ms:.0f} ms]")
for digit in range(10):
    image = base64.b64encode((samples / f"digit_{digit}.png").read_bytes()).decode()
    status, body, ms = call("/predict", json.dumps({"image": image}).encode())
    try:
        answer = json.loads(body)
    except ValueError:
        answer = {}
    check(f"digit {digit}", answer.get("digit") == digit,
          f"read {answer.get('digit')} ({answer.get('confidence', 0):.1%})  [{ms:.0f} ms]")
status, body, ms = call("/predict", b"not json")
check("bad input", status == 400, f"HTTP {status}")
print("ALL CHECKS PASSED" if not failures else f"{failures} CHECK(S) FAILED")
sys.exit(1 if failures else 0)
