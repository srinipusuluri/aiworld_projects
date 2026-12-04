"""Force cold starts and measure them: python deploy/cold_start.py FUNCTION URL [times]"""
import base64
import json
import re
import subprocess
import sys
import time
import urllib.request

name, url = sys.argv[1], sys.argv[2].rstrip("/")
times = int(sys.argv[3]) if len(sys.argv) > 3 else 3


def aws(*args):
    return subprocess.run(["aws", *args], check=True, capture_output=True, text=True).stdout


for number in range(1, times + 1):
    # any configuration change throws away the warm copies
    aws("lambda", "update-function-configuration", "--function-name", name,
        "--description", f"cold start test {time.time():.0f}")
    aws("lambda", "wait", "function-updated-v2", "--function-name", name)
    began = time.perf_counter()
    with urllib.request.urlopen(url + "/health", timeout=90) as response:
        health = json.load(response)
    cold = time.perf_counter() - began
    began = time.perf_counter()
    urllib.request.urlopen(url + "/health", timeout=90).read()
    warm = time.perf_counter() - began
    print(f"try {number}: cold {cold:6.2f} s   warm {warm:5.2f} s   "
          f"model load {health['model_load_seconds']} s", flush=True)
