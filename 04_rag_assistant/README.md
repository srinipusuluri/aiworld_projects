# Project 4: RAG Knowledge Assistant

Ask questions about your own documents (.md, .txt, .pdf) and get answers with
sources. Built with LangChain, FAISS and Chroma. Runs for free on your computer
with Ollama, and can use Claude or OpenAI with your own API key.

**Project book (32 pages):** [AI_Sunday_Project04_RAG_Assistant.pdf](AI_Sunday_Project04_RAG_Assistant.pdf)

![How it works](docs/pipeline.png)

## Quick start

```bash
ollama pull llama3.2:3b                      # install Ollama from ollama.com first
ollama pull nomic-embed-text
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python ingest.py docs_kb                     # build the index
python ask.py "How long can I borrow a telescope?"
streamlit run app.py                         # web page, with file upload
```

If Ollama is not already running, start it with `ollama serve`.

![The web app](docs/app.png)

## Other providers

| Provider | Set this variable | Run |
|---|---|---|
| Claude | `ANTHROPIC_API_KEY` | `python ask.py --provider claude` |
| OpenAI | `OPENAI_API_KEY` | `python ask.py --provider openai` |

Cloud providers receive your question and the retrieved passages, and cost money.
Claude requests turn on server-side refusal fallbacks: if a safety check declines
a request, another Claude model may answer it.

**What was tested:** all outputs in the book come from local models. The Claude
code was tested against a pretend server on the same computer. OpenAI chat and
embeddings were not run. Neither cloud service was called.

## What is inside

| Path | Purpose |
|---|---|
| `docs_kb/` | Documents of an invented school science club |
| `rag/` | Loading, chunking, embeddings, vector stores, BM25, assistant |
| `ingest.py`, `ask.py`, `app.py` | Build the index; ask in terminal or browser |
| `evaluate.py`, `questions.json` | 40 marked questions |
| `examples/` | Experiments: `python -m examples.poisoned` |
| `tests/` | 14 offline tests: `python -m unittest -v` |
| `tools/make_pdf.py` | Recreates the sample PDF manual |

## Results on one laptop (Apple M4, 16 GB)

![Answer results](docs/answers.png)

| System | Look-up | Reasoning | Admits unknown |
|---|---|---|---|
| llama3.2:3b alone | 0/24 | 0/8 | 8/8 |
| llama3.2:3b + RAG | 24/24 | 6/8 | 8/8 |
| llama3.1:8b alone | 1/24 | 0/8 | 8/8 |
| llama3.1:8b + RAG | 24/24 | 6/8 | 8/8 |

The documents are small and tidy, and the same author wrote them and the
questions, so expect lower scores on your own files. Answers are marked by text
patterns, which can miss extra invented details.

Built with Llama. The models are not included here.
