"""Call the handler directly, the way Lambda does. python -m unittest -v"""
import base64
import io
import json
import os
import sys
import unittest
from pathlib import Path

from PIL import Image, ImageDraw

APP = Path(__file__).resolve().parent.parent / "app"
sys.path.insert(0, str(APP))
os.environ.setdefault("BACKEND", "numpy")
import lambda_function  # noqa: E402


def event(method, path, body=None, encoded=False):
    if body is not None and encoded:
        body = base64.b64encode(body.encode()).decode()
    return {"requestContext": {"http": {"method": method}}, "rawPath": path,
            "body": body, "isBase64Encoded": encoded}


def png(picture):
    store = io.BytesIO()
    picture.save(store, "PNG")
    return base64.b64encode(store.getvalue()).decode()


def one():
    picture = Image.new("L", (280, 280), 0)
    ImageDraw.Draw(picture).line([(140, 40), (140, 240)], fill=255, width=22)
    return picture


def call(*args, **kwargs):
    result = lambda_function.handler(event(*args, **kwargs), None)
    kind = result["headers"]["content-type"]
    body = result["body"]
    return result["statusCode"], json.loads(body) if "json" in kind and body else body


class HandlerTest(unittest.TestCase):
    def test_page(self):
        status, body = call("GET", "/")
        self.assertEqual(status, 200)
        self.assertIn("<canvas", body)

    def test_health(self):
        self.assertTrue(call("GET", "/health")[1]["ok"])

    def test_reads_a_one(self):
        status, body = call("POST", "/predict", json.dumps({"image": png(one())}))
        self.assertEqual((status, body["digit"]), (200, 1))

    def test_data_url_and_base64_event(self):
        text = json.dumps({"image": "data:image/png;base64," + png(one())})
        self.assertEqual(call("POST", "/predict", text, encoded=True)[1]["digit"], 1)

    def test_blank(self):
        blank = png(Image.new("L", (100, 100), 0))
        self.assertTrue(call("POST", "/predict", json.dumps({"image": blank}))[1]["blank"])

    def test_bad_input(self):
        for body in (None, "hello", "[]", '{"image": 5}', '{"image": "!!!"}',
                     json.dumps({"image": base64.b64encode(b"not a picture").decode()})):
            self.assertEqual(call("POST", "/predict", body)[0], 400, body)

    def test_too_many_pixels(self):
        huge = png(Image.new("L", (3000, 3000), 0))
        self.assertEqual(call("POST", "/predict", json.dumps({"image": huge}))[0], 400)

    def test_very_thin_picture(self):
        thin = Image.new("L", (3, 100000), 0)
        thin.putpixel((1, 0), 255)
        thin.putpixel((1, 99999), 255)
        status, body = call("POST", "/predict", json.dumps({"image": png(thin)}))
        self.assertEqual((status, body.get("blank")), (200, True))

    def test_preflight_and_unknown(self):
        self.assertEqual(call("OPTIONS", "/predict")[0], 204)
        self.assertEqual(call("GET", "/nothing")[0], 404)


if __name__ == "__main__":
    unittest.main()
