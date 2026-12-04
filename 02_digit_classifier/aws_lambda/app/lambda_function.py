"""AWS Lambda handler: one function serves the web page and the API.

GET  /          the drawing page
GET  /health    is the model loaded?
POST /predict   {"image": "<base64 PNG or JPEG>"}  ->  digit and probabilities

Works behind a Lambda Function URL or an API Gateway HTTP API.
"""
import base64
import binascii
import io
import json
import logging
import os
import time
from pathlib import Path

from PIL import Image

import backend
from digits.preprocess import to_mnist

UNSURE = 0.80
MAX_BYTES = 1_000_000      # largest picture we accept
MAX_PIXELS = 4_000_000     # stops "decompression bomb" pictures
ORIGIN = os.environ.get("ALLOWED_ORIGIN", "*")

# Done once per cold start, then reused by every warm request.
_started = time.perf_counter()
PREDICT = backend.load()
LOAD_SECONDS = round(time.perf_counter() - _started, 2)
PAGE = (Path(__file__).parent / "web" / "index.html").read_text("utf-8")


def reply(status, body, kind="application/json"):
    return {
        "statusCode": status,
        "headers": {
            "content-type": kind,
            "access-control-allow-origin": ORIGIN,
            "access-control-allow-methods": "GET,POST,OPTIONS",
            "access-control-allow-headers": "content-type",
            "x-content-type-options": "nosniff",
            "cache-control": "no-store",
        },
        "body": body if isinstance(body, str) else json.dumps(body),
    }


def read_picture(event):
    """Turn the request body into a PIL image, or raise ValueError."""
    try:
        body = event.get("body") or ""
        if event.get("isBase64Encoded"):
            body = base64.b64decode(body).decode("utf-8")
        text = json.loads(body)["image"]
        raw = base64.b64decode(text.split(",", 1)[-1], validate=True)
    except (KeyError, TypeError, AttributeError, UnicodeError,
            json.JSONDecodeError, binascii.Error) as error:
        raise ValueError('Send JSON like {"image": "<base64 PNG>"}') from error
    if len(raw) > MAX_BYTES:
        raise ValueError("Picture is larger than 1 MB")
    try:
        picture = Image.open(io.BytesIO(raw), formats=("PNG", "JPEG"))
        if picture.width * picture.height > MAX_PIXELS:
            raise ValueError("Picture has too many pixels")
        picture.load()
    except (OSError, SyntaxError, Image.DecompressionBombError) as error:
        raise ValueError("Not a readable PNG or JPEG picture") from error
    return picture


def predict(event):
    try:
        picture = read_picture(event)
    except ValueError as error:
        return reply(400, {"error": str(error)})
    began = time.perf_counter()
    try:
        small = to_mnist(picture)
        if small is None:
            return reply(200, {"blank": True})
        p = PREDICT(small)
    except Exception:               # log the details, tell the caller little
        logging.exception("prediction failed")
        return reply(500, {"error": "Could not read that picture"})
    digit = int(p.argmax())
    return reply(200, {
        "digit": digit,
        "confidence": round(float(p[digit]), 4),
        "sure": bool(p[digit] >= UNSURE),
        "probabilities": [round(float(v), 4) for v in p],
        "milliseconds": round((time.perf_counter() - began) * 1000, 1),
    })


def handler(event, context):
    http = event.get("requestContext", {}).get("http", {})
    method, path = http.get("method", "GET"), event.get("rawPath", "/")
    if method == "OPTIONS":
        return reply(204, "")
    if method == "GET" and path == "/":
        return reply(200, PAGE, "text/html; charset=utf-8")
    if method == "GET" and path == "/health":
        return reply(200, {"ok": True, "backend": backend.BACKEND,
                           "model_load_seconds": LOAD_SECONDS})
    if method == "POST" and path == "/predict":
        return predict(event)
    return reply(404, {"error": "Not found"})
