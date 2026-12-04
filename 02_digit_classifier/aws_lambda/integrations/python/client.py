"""Use the model from any Python program: python client.py URL picture.png"""
import base64
import json
import sys
import urllib.request
from pathlib import Path


def read_digit(url, path):
    image = base64.b64encode(Path(path).read_bytes()).decode()
    request = urllib.request.Request(
        url.rstrip("/") + "/predict",
        data=json.dumps({"image": image}).encode(),
        headers={"content-type": "application/json"})
    with urllib.request.urlopen(request, timeout=60) as response:
        return json.load(response)


if __name__ == "__main__":
    answer = read_digit(sys.argv[1], sys.argv[2])
    if answer.get("blank"):
        print("the picture looks blank")
    else:
        print(f"digit {answer['digit']} with confidence {answer['confidence']:.1%}")
