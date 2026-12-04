"""Print a Lambda test event that sends one picture to /predict."""
import base64
import json
import sys
from pathlib import Path

image = base64.b64encode(Path(sys.argv[1]).read_bytes()).decode()
print(json.dumps({"requestContext": {"http": {"method": "POST"}},
                  "rawPath": "/predict",
                  "body": json.dumps({"image": image})}))
