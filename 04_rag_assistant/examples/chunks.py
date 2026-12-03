"""Look at what the splitter produces."""
from rag.chunker import chunk
from rag.loaders import load_file

for c in chunk(load_file("docs_kb/club_handbook.md"), size=200, overlap=30)[2:5]:
    print(f"--- chunk {c.metadata['id']}, {len(c.page_content)} characters")
    print(c.page_content)
