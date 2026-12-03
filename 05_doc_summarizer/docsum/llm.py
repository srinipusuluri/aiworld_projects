"""Create the chat model: free local, OpenAI or Gemini."""
import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Provider:
    model: str
    context: int                  # tokens we allow ourselves per request
    keys: tuple = ()


PROVIDERS = {
    "ollama": Provider("llama3.2:3b", 8192),
    "openai": Provider("gpt-6-luna", 100_000, ("OPENAI_API_KEY",)),
    "gemini": Provider("gemini-3.8-flash", 100_000, ("GOOGLE_API_KEY", "GEMINI_API_KEY")),
}


class MissingKey(Exception):
    pass


def make_llm(provider="ollama", model=None, context=None, **extra):
    if provider not in PROVIDERS:
        raise ValueError(f"Unknown provider {provider!r}. Choose from {list(PROVIDERS)}")
    p = PROVIDERS[provider]
    model = model or os.environ.get(f"{provider.upper()}_MODEL") or p.model
    if p.keys and "api_key" not in extra and not any(os.environ.get(k) for k in p.keys):
        raise MissingKey(f"{provider} needs an API key. Set {' or '.join(p.keys)}.")
    if provider == "ollama":
        from langchain_ollama import ChatOllama
        # num_ctx is the context window. Ollama silently cuts anything longer!
        return ChatOllama(model=model, temperature=0, seed=7,
                          num_ctx=context or p.context, num_predict=600, **extra)
    if provider == "openai":
        from langchain_openai import ChatOpenAI
        return ChatOpenAI(model=model, **extra)
    from langchain_google_genai import ChatGoogleGenerativeAI
    return ChatGoogleGenerativeAI(model=model, **extra)
