"""One place that knows how to create a chat model for each provider."""
import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Provider:
    label: str
    default_model: str
    model_env: str            # environment variable that overrides the model
    key_envs: tuple = ()      # any one of these must be set; empty = no key

    @property
    def model(self):
        return os.environ.get(self.model_env) or self.default_model

    def ready(self):
        return not self.key_envs or any(os.environ.get(k) for k in self.key_envs)


PROVIDERS = {
    "ollama": Provider("Ollama (on your computer, free)", "llama3.2:3b",
                       "OLLAMA_MODEL"),
    "claude": Provider("Claude (Anthropic)", "claude-opus-5-5",
                       "CLAUDE_MODEL", ("ANTHROPIC_API_KEY",)),
    "openai": Provider("OpenAI", "gpt-6-luna",
                       "OPENAI_MODEL", ("OPENAI_API_KEY",)),
    "gemini": Provider("Gemini (Google)", "gemini-3.8-flash",
                       "GEMINI_MODEL", ("GOOGLE_API_KEY", "GEMINI_API_KEY")),
}


def make_claude(model, **extra):
    from langchain_anthropic import ChatAnthropic
    # No temperature here: Claude Opus 5.5 does not accept sampling settings.
    return ChatAnthropic(
        model=model,
        max_tokens=16000,
        output_config={"effort": "low"},          # quick answers for chat
        betas=["server-side-fallback-2026-07-01"],
        model_kwargs={"fallbacks": "default"},    # retry refusals server-side
        **extra)


def make_model(name="ollama", model=None, temperature=0.0, seed=7, **extra):
    """Return a LangChain chat model. All of them share the same methods."""
    if name not in PROVIDERS:
        raise ValueError(f"Unknown provider {name!r}. Choose from {list(PROVIDERS)}")
    p = PROVIDERS[name]
    model = model or p.model
    if not p.ready() and "api_key" not in extra:
        raise MissingKey(f"{p.label} needs an API key. Set {' or '.join(p.key_envs)}.")
    if name == "ollama":
        from langchain_ollama import ChatOllama
        return ChatOllama(model=model, temperature=temperature, seed=seed,
                          num_ctx=4096, num_predict=400, **extra)
    if name == "claude":
        return make_claude(model, **extra)
    if name == "openai":
        from langchain_openai import ChatOpenAI
        return ChatOpenAI(model=model, stream_usage=True, **extra)
    from langchain_google_genai import ChatGoogleGenerativeAI
    return ChatGoogleGenerativeAI(model=model, **extra)


class MissingKey(Exception):
    pass
