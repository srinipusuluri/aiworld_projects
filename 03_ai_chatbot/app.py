"""Web chat page.   streamlit run app.py"""
import streamlit as st

from chatbot import PROVIDERS, ChatMemory, Chatbot, make_model
from chatbot.errors import friendly_error
from chatbot.personas import PERSONAS

st.set_page_config(page_title="Sunny Chatbot", page_icon="\N{SPEECH BALLOON}")
st.title("\N{SPEECH BALLOON} Sunny, your AI assistant")

with st.sidebar:
    st.header("Settings")
    provider = st.selectbox("Provider", list(PROVIDERS),
                            format_func=lambda k: PROVIDERS[k].label)
    model = st.text_input("Model", PROVIDERS[provider].model, key=f"model_{provider}")
    persona = st.selectbox("Persona", list(PERSONAS))
    temperature = st.slider("Creativity (Ollama only)", 0.0, 1.5, 0.3, 0.1,
                            disabled=provider != "ollama")
    budget = st.slider("Memory budget (tokens)", 200, 4000, 2000, 200)
    if not PROVIDERS[provider].ready():
        st.warning(f"Set {' or '.join(PROVIDERS[provider].key_envs)} and restart.")

state = st.session_state
state.setdefault("memory", ChatMemory())
state.memory.max_tokens = budget

with st.sidebar:
    if st.button("New chat", use_container_width=True):
        state.memory.clear()

for question, answer in state.memory.turns:
    st.chat_message("user").write(question)
    st.chat_message("assistant").write(answer)

if question := st.chat_input("Ask me anything"):
    st.chat_message("user").write(question)
    with st.chat_message("assistant"):
        try:
            extra = {"temperature": temperature, "seed": None} if provider == "ollama" else {}
            bot = Chatbot(make_model(provider, model, **extra), persona, state.memory)
            st.write_stream(bot.stream(question))
            r = bot.last
            st.caption(f"{model} · {r.seconds:.1f}s · {r.input_tokens} tokens in · "
                       f"{r.output_tokens} out")
            for w in r.warnings:
                st.info(w)
        except Exception as e:
            st.error(friendly_error(e))

with st.sidebar:                       # drawn last, so it includes the new turn
    transcript = "".join(f"You: {q}\n\nSunny: {a}\n\n" for q, a in state.memory.turns)
    st.download_button("Download chat", transcript or "(empty)", "chat.txt",
                       use_container_width=True)
    st.caption(f"Turns saved: {len(state.memory.turns)} · "
               f"sent next time: {len(state.memory.window())}")
    st.caption("AI answers can be wrong. Check important facts.")
