"""Web app. Run with: streamlit run app.py"""
import streamlit as st
from PIL import Image

from digits.predictor import UNSURE, load_model, read_digit
from pad import digit_pad

st.set_page_config(page_title="Digit Classifier", layout="wide")


@st.cache_resource(show_spinner="Loading the model...")
def get_model(name):
    return load_model(name)


def show(picture, model):
    answer = None if picture is None else read_digit(model, picture)
    if answer is None:
        st.info("Draw or upload one digit.")
        return
    digit, p, small = answer
    if p[digit] >= UNSURE:
        st.success(f"I read a **{digit}** ({p[digit]:.1%})")
    else:
        st.warning(f"Maybe a **{digit}**, but I am not sure ({p[digit]:.1%})")
    seen, chart = st.columns([1, 3])
    seen.image(Image.fromarray((small * 255).astype("uint8")).resize(
        (140, 140), Image.Resampling.NEAREST), caption="What the model sees")
    chart.bar_chart({"digit": [str(d) for d in range(10)],
                     "probability": p.tolist()},
                    x="digit", y="probability", height=240)


st.title("Handwritten Digit Classifier")
st.caption("AI Sunday, Project 2. Trained on MNIST.")
name = st.selectbox("Model", ["cnn_augmented", "cnn", "mlp", "linear"])
model = get_model(name)
draw, upload = st.tabs(["Draw", "Upload a picture"])

with draw:
    left, right = st.columns([2, 3])
    with left:
        drawing = digit_pad()
    with right:
        show(drawing, model)

with upload:
    file = st.file_uploader("A photo or scan of one digit",
                            type=["png", "jpg", "jpeg"])
    show(Image.open(file) if file else None, model)
