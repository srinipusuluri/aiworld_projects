# Project 3: AI Chatbot (LLM Powered)

Your own AI assistant, built with LangChain. It runs for free on your computer
with Ollama, and can also use Claude, OpenAI or Gemini with your own API key.

**Project book (33 pages):** [AI_Sunday_Project03_AI_Chatbot.pdf](AI_Sunday_Project03_AI_Chatbot.pdf)

![The web chat app](docs/app.png)

## Quick start

```bash
ollama pull llama3.2:3b                      # install Ollama from ollama.com first
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python chat.py                               # terminal chat
streamlit run app.py                         # web chat
```

If Ollama is not already running, start it with `ollama serve`.

## Other providers

| Provider | Set this variable | Run |
|---|---|---|
| Claude | `ANTHROPIC_API_KEY` | `python chat.py --provider claude` |
| OpenAI | `OPENAI_API_KEY` | `python chat.py --provider openai` |
| Gemini | `GOOGLE_API_KEY` | `python chat.py --provider gemini` |

Cloud services cost money. Model names and prices were current in December 2026.

**What was tested:** all outputs in the book come from local Llama models. The
Claude code was tested against a pretend server on the same computer. The
OpenAI and Gemini paths were only checked up to creating the model object.
None of the three cloud services was called.

Claude requests turn on server-side refusal fallbacks: if a safety check
declines a request, another Claude model may answer it.

## How it fits together

![Project map](docs/architecture.png)

## What is inside

| Path | Purpose |
|---|---|
| `chatbot/` | Providers, personas, memory, input checks, errors, bot, costs |
| `chat.py`, `app.py` | Terminal and web chat |
| `claude_direct.py` | The same chat with the Anthropic SDK, without LangChain |
| `evaluate.py` | A 20-item quiz: `python evaluate.py llama3.2:3b llama3.1:8b` |
| `examples/` | Small experiments: `python -m examples.forgets` |
| `tests/` | 15 offline tests: `python -m unittest -v` |

## Results on one laptop (Apple M4, 16 GB)

![Quiz results](docs/quiz.png)

| Model | Quiz score | Median answer time |
|---|---|---|
| llama3.2:3b | 17/20 | 0.36 s |
| llama3.1:8b | 19/20 | 0.78 s |

The quiz is very small, so treat the scores as a demonstration of how to
measure, not as a ranking of the models.

Built with Llama. Llama models are by Meta and are not included here.
