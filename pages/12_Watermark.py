"""Add a text watermark to a PDF."""
from __future__ import annotations

import fitz
import streamlit as st

from utils import page_header, parse_page_ranges, pdf_page_count

page_header("Watermark", icon="💧")
st.write("Stamp a text watermark onto a PDF.")

uploaded = st.file_uploader("Upload a PDF", type=["pdf"])
if uploaded is None:
    st.info("Upload a PDF.")
    st.stop()

pdf_bytes = uploaded.read()
total = pdf_page_count(pdf_bytes)
st.write(f"**{uploaded.name}** — {total} pages")

text = st.text_input("Watermark text", value="CONFIDENTIAL")

c1, c2, c3 = st.columns(3)
with c1:
    size = st.slider("Font size", 16, 200, 72, 1)
with c2:
    opacity = st.slider("Opacity", 0.05, 1.0, 0.18, 0.05)
with c3:
    rotation = st.slider("Rotation (°)", -90, 90, 45, 5)

c4, c5 = st.columns(2)
with c4:
    color_hex = st.color_picker("Color", "#888888")
with c5:
    ranges_text = st.text_input("Pages (blank = all)", placeholder="1-3, 5")


def hex_to_rgb01(h: str) -> tuple[float, float, float]:
    h = h.lstrip("#")
    return (int(h[0:2], 16) / 255, int(h[2:4], 16) / 255, int(h[4:6], 16) / 255)


if st.button("💧 Add watermark", type="primary", disabled=not text.strip()):
    try:
        indices = parse_page_ranges(ranges_text, total)
    except ValueError as e:
        st.error(str(e))
        st.stop()

    color = hex_to_rgb01(color_hex)

    with fitz.open(stream=pdf_bytes, filetype="pdf") as doc:
        for i in indices:
            page = doc[i]
            pw, ph = page.rect.width, page.rect.height
            # Horizontal strip centered vertically; rotated about the page center.
            strip_h = max(size * 1.4, 10)
            y0 = (ph - strip_h) / 2
            strip = fitz.Rect(0, y0, pw, y0 + strip_h)
            center = fitz.Point(pw / 2, ph / 2)
            morph = (center, fitz.Matrix(rotation))
            page.insert_textbox(
                strip,
                text,
                fontname="helv",
                fontsize=size,
                color=color,
                align=fitz.TEXT_ALIGN_CENTER,
                rotate=0,
                morph=morph,
                fill_opacity=opacity,
                stroke_opacity=opacity,
            )
        data = doc.tobytes()

    st.success(f"Watermarked {len(indices)} page(s).")
    st.download_button(
        "⬇️ Download watermarked PDF",
        data=data,
        file_name="watermarked.pdf",
        mime="application/pdf",
        type="primary",
    )
