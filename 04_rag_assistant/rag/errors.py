"""Turn library exceptions into messages a beginner can act on."""

MESSAGES = {
    "AuthenticationError": "The API key was rejected. Check that it is correct.",
    "PermissionDeniedError": "Your key is not allowed to use this model.",
    "NotFoundError": "That model name was not found. Check the spelling.",
    "RateLimitError": "Too many requests. Wait a little, then try again.",
    "APIConnectionError": "Could not reach the server. Check your internet.",
    "ConnectError": "Could not connect. For Ollama, run: ollama serve",
    "ConnectionError": "Could not connect. For Ollama, run: ollama serve",
}


def friendly_error(error):
    name = type(error).__name__
    if name in ("MissingKey", "ValueError"):
        return str(error)
    if name == "ResponseError" and getattr(error, "status_code", None) == 404:
        return "Ollama does not have that model yet. Run: ollama pull <model>"
    if isinstance(error, FileNotFoundError):
        return f"File not found: {error.filename}. Did you run ingest.py?"
    for cls in type(error).__mro__:           # most specific class first
        if cls.__name__ in MESSAGES:
            return MESSAGES[cls.__name__]
    return f"Something went wrong ({name}): {error}"
