"""Web page: ask your documents.   streamlit run app.py"""
import tempfile
from pathlib import Path

import streamlit as st

from rag import Assistant, Index
from rag.assistant import where
from rag.embeddings import make_embedder
from rag.errors import friendly_error
from rag.llm import DEFAULTS, make_llm
from rag.loaders import KINDS

st.set_page_config(page_title="Knowledge Assistant", page_icon="\N{BOOKS}")
st.title("\N{BOOKS} Knowledge Assistant")

with st.sidebar:
    st.header("Documents")
    uploads = st.file_uploader("Add your own (optional)", type=[k[1:] for k in KINDS],
                               accept_multiple_files=True)
    st.header("Settings")
    provider = st.selectbox("Provider", list(DEFAULTS))
    model = st.text_input("Model", DEFAULTS[provider], key=f"model_{provider}")
    mode = st.selectbox("Search", ["hybrid", "semantic", "keyword"])
    k = st.slider("Sources to read", 1, 8, 4)


@st.cache_resource(show_spinner="Reading and indexing the documents...")
def build_index(files):
    """files: tuple of (name, bytes). Cached, so we only index when they change."""
    if not files:
        return Index.build("docs_kb", make_embedder())
    with tempfile.TemporaryDirectory() as folder:
        for name, data in files:
            Path(folder, Path(name).name).write_bytes(data)
        return Index.build(folder, make_embedder())


try:
    index = build_index(tuple((f.name, f.getvalue()) for f in uploads or []))
except Exception as e:
    st.error(friendly_error(e))
    st.stop()

names = sorted({c.metadata["source"] for c in index.chunks})
st.caption(f"{len(names)} documents, {len(index.chunks)} chunks: " + ", ".join(names))

if question := st.chat_input("Ask a question about the documents"):
    st.chat_message("user").write(question)
    with st.chat_message("assistant"):
        try:
            assistant = Assistant(index, make_llm(provider, model), k, mode)
            st.write_stream(assistant.stream(question))
            a = assistant.last
            for w in a.warnings:
                st.warning(w)
            st.caption(f"{model} · {a.seconds:.1f}s · check the sources below")
            for n, (chunk, score) in enumerate(a.sources, 1):
                mark = " \N{WHITE HEAVY CHECK MARK} cited" if n in a.cited else ""
                with st.expander(f"[{n}] {where(chunk)} · similarity {score:.2f}{mark}",
                                 expanded=n in a.cited):
                    st.text(chunk.page_content)
        except Exception as e:
            st.error(friendly_error(e))
else:
    st.info("Try: How long can I borrow a telescope?")
