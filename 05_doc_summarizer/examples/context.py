"""What happens when a document does not fit? Nothing warns you."""
from docsum import load
from docsum.llm import make_llm

doc = load("samples/garden_report.pdf")
question = (f"{doc.text}\n\nQuestion: In what year was this garden founded? "
            "Answer with the year, or say 'not stated'.")
print(f"we are sending about {doc.tokens:,} tokens\n")
for window in (8192, 1024):
    reply = make_llm("ollama", context=window).invoke(question)
    print(f"window {window:5}: model read {reply.usage_metadata['input_tokens']:,} "
          f"tokens -> {reply.content.strip()}")
