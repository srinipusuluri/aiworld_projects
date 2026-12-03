"""What happens when an old document disagrees with a new one?"""
import shutil
import tempfile
from pathlib import Path

from rag import Assistant, Index
from rag.embeddings import make_embedder
from rag.llm import make_llm

with tempfile.TemporaryDirectory() as folder:
    shutil.copytree("docs_kb", folder, dirs_exist_ok=True)
    Path(folder, "handbook_2019.md").write_text(
        "# Club Handbook 2019\n\n## Fees\n"
        "The membership fee is 10 dollars per school year.\n")
    assistant = Assistant(Index.build(folder, make_embedder()), make_llm("ollama"))
    a = assistant.ask("How much is the membership fee?")
    print(a.text)
    for n, (c, score) in enumerate(a.sources[:3], 1):
        print(f"  [{n}] {c.metadata['source']:20} similarity {score:.2f}")
