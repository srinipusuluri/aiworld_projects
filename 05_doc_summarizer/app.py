"""Web page: summarize a document and ask about it.   streamlit run app.py"""
import re
import tempfile
from pathlib import Path

import streamlit as st

from docsum import DocQA, load, summarize
from docsum.check import unsupported_numbers
from docsum.errors import friendly_error
from docsum.llm import PROVIDERS, make_llm
from docsum.loaders import KINDS
from docsum.summarize import METHODS, STYLES

SAMPLES = Path(__file__).resolve().parent / "samples"
st.set_page_config(page_title="Document Summarizer", page_icon="\N{PAGE FACING UP}")
st.title("\N{PAGE FACING UP} Document Summarizer and Q&A")

with st.sidebar:
    st.header("Document")
    upload = st.file_uploader("Upload a file", type=[k[1:] for k in KINDS])
    sample = st.selectbox("or try a sample", sorted(p.name for p in SAMPLES.iterdir()
                                                    if p.suffix in KINDS))
    st.header("Model")
    provider = st.selectbox("Provider", list(PROVIDERS))
    model = st.text_input("Model name", PROVIDERS[provider].model, key=f"m_{provider}")

try:
    if upload:
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder, Path(upload.name).name)
            path.write_bytes(upload.getvalue())
            doc = load(path)
    else:
        doc = load(SAMPLES / sample)
except Exception as e:
    st.error(friendly_error(e))
    st.stop()

context = PROVIDERS[provider].context
st.caption(f"{doc.name} · {len(doc.pages)} pages · about {doc.tokens:,} tokens")
key = (doc.name, hash(doc.text), provider, model)
if st.session_state.get("key") != key:                # new document: start fresh
    st.session_state.update(key=key, summary=None, chat=[])

summary_tab, question_tab = st.tabs(["Summary", "Questions"])

with summary_tab:
    left, right = st.columns(2)
    style = left.selectbox("Style", list(STYLES))
    method = right.selectbox("Method", ["auto", *METHODS])
    if st.button("Summarize", type="primary"):
        try:
            with st.status("Reading...") as status:
                r = summarize(doc, make_llm(provider, model), style, method, context,
                              progress=lambda m: status.update(label=m))
                status.update(label="Done", state="complete")
            st.session_state.summary = (r, unsupported_numbers(r.text, doc.text + STYLES[style]))
        except Exception as e:
            st.error(friendly_error(e))
    if st.session_state.summary:
        r, strange = st.session_state.summary
        for w in r.warnings:
            st.warning(w)
        text = re.sub(r"(?m)^[ \t]*\u2022[ \t]*", "- ", r.text)    # real list items
        st.markdown(text.replace("$", "\\$"))
        st.caption(f"{r.method} · {r.calls} model calls · {r.tokens_in:,} tokens in · "
                   f"{r.seconds:.1f}s")
        if strange:
            st.error("Not found in the document, please check: " + ", ".join(strange))
        st.download_button("Download", r.text, f"summary_of_{Path(doc.name).stem}.txt")

with question_tab:
    question = st.chat_input("Ask about this document")
    if question:
        try:
            qa = DocQA(doc, make_llm(provider, model), context)
            with st.spinner("Looking..."):
                st.session_state.chat.append((question, qa.ask(question)))
        except Exception as e:
            st.error(friendly_error(e))
    for q, r in st.session_state.chat:
        st.chat_message("user").write(q)
        with st.chat_message("assistant"):
            st.write(r.answer.replace("$", "\\$"))
            if r.quote and r.page:
                st.success(f"Found on page {r.page}: “{r.quote}”".replace("$", "\\$"))
            for w in r.warnings:
                st.warning(w)
    if not st.session_state.chat:
        st.info("Each answer comes with a quote that the program looks for in your file.")
