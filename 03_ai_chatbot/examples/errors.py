"""What the user sees when something goes wrong."""
import os

from chatbot import Chatbot, make_model
from chatbot.errors import friendly_error

os.environ.pop("ANTHROPIC_API_KEY", None)
cases = {
    "Missing key": lambda: make_model("claude"),
    "Server not running": lambda: make_model("ollama", base_url="http://127.0.0.1:9"),
    "Model not downloaded": lambda: make_model("ollama", "no-such-model"),
    "Empty question": lambda: make_model("ollama"),
}
for name, build in cases.items():
    try:
        Chatbot(build()).ask("" if name == "Empty question" else "Hi")
    except Exception as error:
        print(f"{name:22} -> {friendly_error(error)}")
