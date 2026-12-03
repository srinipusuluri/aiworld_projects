"""Create the chat model that writes the final answer."""
import os

DEFAULTS = {"ollama": "llama3.2:3b", "claude": "claude-opus-5-5", "openai": "gpt-6-luna"}
KEYS = {"claude": "ANTHROPIC_API_KEY", "openai": "OPENAI_API_KEY"}


class MissingKey(Exception):
    pass


def make_llm(provider="ollama", model=None, **extra):
    if provider not in DEFAULTS:
        raise ValueError(f"Unknown provider {provider!r}. Choose from {list(DEFAULTS)}")
    model = model or os.environ.get(f"{provider.upper()}_MODEL") or DEFAULTS[provider]
    key = KEYS.get(provider)
    if key and not os.environ.get(key) and "api_key" not in extra:
        raise MissingKey(f"{provider} needs an API key. Set {key}.")
    if provider == "ollama":
        from langchain_ollama import ChatOllama
        return ChatOllama(model=model, temperature=0, seed=7, num_ctx=4096,
                          num_predict=300, **extra)
    if provider == "claude":
        from langchain_anthropic import ChatAnthropic
        # Claude Opus 5.5 takes no temperature setting.
        return ChatAnthropic(model=model, max_tokens=16000,
                             output_config={"effort": "low"},
                             betas=["server-side-fallback-2026-07-01"],
                             model_kwargs={"fallbacks": "default"}, **extra)
    from langchain_openai import ChatOpenAI
    return ChatOpenAI(model=model, stream_usage=True, **extra)
