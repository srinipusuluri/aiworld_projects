# Project 5: Document Summarizer & Q&A

Summarize PDF, text and Markdown files, ask questions about them, and get a
quote that the program checks against the document. Built with LangChain. Runs
for free on your computer with Ollama, or with OpenAI or Gemini and your own key.

**Project book (31 pages):** [AI_Sunday_Project05_Document_Summarizer.pdf](AI_Sunday_Project05_Document_Summarizer.pdf)

![The web app](docs/app.png)

## Quick start

```bash
ollama pull llama3.2:3b                      # install Ollama from ollama.com first
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python summarize.py samples/garden_report.pdf
python ask.py samples/garden_report.pdf "Who is taking over as coordinator?"
streamlit run app.py                         # web page, with file upload
```

If Ollama is not already running, start it with `ollama serve`.

## Three summary methods

![Stuff, map-reduce and refine](docs/methods.png)

## Other providers

| Provider | Set this variable | Add to the command |
|---|---|---|
| OpenAI | `OPENAI_API_KEY` | `--provider openai` |
| Gemini | `GOOGLE_API_KEY` | `--provider gemini` |

Cloud providers receive your whole document and cost money.

**What was tested:** all outputs in the book come from local Llama models. The
OpenAI code was tested against a pretend server on the same computer. Gemini was
only checked for a missing key. Neither cloud service was called.

## What is inside

| Path | Purpose |
|---|---|
| `docsum/` | Loading, splitting, summarizing, Q&A, extraction, checks, scores |
| `summarize.py`, `ask.py`, `app.py` | Terminal and web tools |
| `samples/` | Invented documents to try |
| `evaluate.py`, `facts.json`, `questions.json` | 20 key facts and 24 questions |
| `examples/` | Experiments: `python -m examples.context` |
| `tests/` | 17 offline tests: `python -m unittest -v` |

## Results on one laptop (Apple M4, 16 GB)

![Summary methods compared](docs/compare.png)

Key facts kept, out of 20:

| Method | llama3.2:3b | llama3.1:8b |
|---|---|---|
| Whole document | 11 | 13 |
| Context window too small | 6 | 7 |
| Map-reduce | 9 | 14 |
| Refine | 15 | 14 |

Questions (18 answerable, 6 not in the document):

| System | Answerable | Said it was not there |
|---|---|---|
| llama3.2:3b, whole document | 16/18 | 5/6 |
| llama3.2:3b, keyword search | 17/18 | 3/6 |
| llama3.1:8b, whole document | 16/18 | 5/6 |
| llama3.1:8b, keyword search | 17/18 | 6/6 |

These come from one invented report. Runs can differ by a fact or a question, so
treat small gaps as noise. A planted instruction inside a document took over the
summary completely: do not trust summaries of files from strangers.

Built with Llama. The models are not included here.
