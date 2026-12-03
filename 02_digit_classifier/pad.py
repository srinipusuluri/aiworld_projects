"""A small drawing pad for Streamlit: plain HTML canvas and JavaScript."""
import base64
import io

import streamlit as st
from PIL import Image

HTML = """
<canvas width="280" height="280"></canvas><br>
<button type="button">Clear</button>
"""

CSS = """
canvas { background: black; border-radius: 12px; cursor: crosshair;
         touch-action: none; }
button { margin-top: 8px; padding: 6px 22px; border-radius: 8px;
         border: 1px solid #94a3b8; background: white; cursor: pointer; }
"""

JS = """
export default function ({ parentElement, setStateValue }) {
  const canvas = parentElement.querySelector("canvas")
  const pen = canvas.getContext("2d")
  pen.lineWidth = 20
  pen.lineCap = pen.lineJoin = "round"
  pen.strokeStyle = "white"
  let drawing = false
  const point = (e) => [e.offsetX, e.offsetY]
  const send = () => setStateValue("image", canvas.toDataURL("image/png"))
  canvas.onpointerdown = (e) => {
    drawing = true
    canvas.setPointerCapture(e.pointerId)
    pen.beginPath()
    pen.moveTo(...point(e))
    pen.lineTo(...point(e))
    pen.stroke()
  }
  canvas.onpointermove = (e) => {
    if (!drawing) return
    pen.lineTo(...point(e))
    pen.stroke()
  }
  canvas.onpointerup = () => { drawing = false; send() }
  parentElement.querySelector("button").onclick = () => {
    pen.clearRect(0, 0, canvas.width, canvas.height)
    setStateValue("image", null)
  }
}
"""

_pad = st.components.v2.component("digit_pad", html=HTML, css=CSS, js=JS)


def digit_pad(key="pad"):
    """Show the pad. Returns what was drawn as a PIL image, or None."""
    result = _pad(key=key, default={"image": None},
                  on_image_change=lambda: None)
    if not result.image:
        return None
    raw = base64.b64decode(result.image.split(",", 1)[1])
    drawn = Image.open(io.BytesIO(raw)).convert("RGBA")
    black = Image.new("RGBA", drawn.size, "black")
    return Image.alpha_composite(black, drawn)
