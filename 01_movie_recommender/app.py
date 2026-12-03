"""Web app. Run with: streamlit run app.py"""
import numpy as np
import streamlit as st

from recommender.engine import Engine

st.set_page_config(page_title="Smart Movie Recommender", page_icon="\N{CLAPPER BOARD}",
                   layout="wide")


@st.cache_resource(show_spinner="Training the models...")
def get_engine():
    return Engine()


engine = get_engine()
titles = engine.movies.title.tolist()
popular = np.argsort(-engine.count, kind="stable")  # familiar titles first
options = [titles[i] for i in popular]
number = {t: i for i, t in enumerate(titles)}

st.title("\N{CLAPPER BOARD} Smart Movie Recommender")
st.caption("AI Sunday, Project 1. Data: MovieLens (GroupLens).")
for_you, alike = st.tabs(["For you", "Similar movies"])

with for_you:
    chosen = st.multiselect("Pick movies you have seen", options,
                            default=["Toy Story (1995)", "Matrix, The (1999)"])
    stars = [st.slider(t, 0.5, 5.0, 5.0, 0.5) for t in chosen]
    method = st.selectbox("Engine", ["hybrid", "knn", "svd", "content",
                                     "popular", "top-rated"])
    if not chosen:
        st.info("Pick at least one movie to begin.")
    else:
        items = np.array([number[t] for t in chosen])
        picks = engine.recommend(items, np.array(stars), model=method)
        for rank, (i, why) in enumerate(picks, 1):
            row = engine.movies.iloc[i]
            st.markdown(f"**{rank}. {row.title}**  \n"
                        f"{row.genres.replace('|', ' · ')}")
            if why:
                st.caption("Because you liked "
                           + ", ".join(engine.title(j) for j in why))

with alike:
    pick = st.selectbox("Movie", options)
    by = st.radio("Compare by", ["knn", "content"], horizontal=True,
                  format_func={"knn": "Audience behaviour",
                               "content": "Genres and tags"}.get)
    st.table([{"Movie": engine.title(j), "Similarity": round(s, 3)}
              for j, s in engine.similar(number[pick], by=by)])
