"""A Streamlit page hosted anywhere that uses Lambda as its model server.

API_URL=https://... streamlit run streamlit_app.py
"""
import base64
import os

import requests
import streamlit as st

url = os.environ["API_URL"].rstrip("/")
st.title("Digit Classifier (model on AWS Lambda)")
file = st.file_uploader("A picture of one digit", type=["png", "jpg", "jpeg"])
if file:
    st.image(file, width=140)
    image = base64.b64encode(file.getvalue()).decode()
    reply = requests.post(f"{url}/predict", json={"image": image}, timeout=60)
    if reply.ok and not reply.json().get("blank"):
        answer = reply.json()
        st.success(f"I read a {answer['digit']} ({answer['confidence']:.1%})")
    else:
        st.error("Could not read a digit from that picture.")
