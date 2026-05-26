"""Rotate pages of a PDF."""
from __future__ import annotations

import fitz
import streamlit as st

from utils import page_header, parse_page_ranges, pdf_page_count

page_header("Rotate Pages", icon="🔁")
st.write("Rotate selected pages of a PDF.")

uploaded = st.file_uploader("Upload a PDF", type=["pdf"])
if uploaded is None:
    st.info("Upload a PDF.")
    st.stop()

pdf_bytes = uploaded.read()
total = pdf_page_count(pdf_bytes)
st.write(f"**{uploaded.name}** — {total} pages")

c1, c2 = st.columns([2, 1])
with c1:
    ranges_text = st.text_input(
        "Pages to rotate (blank = all)",
        placeholder="1-3, 5, 7-10",
    )
with c2:
    rotation = st.selectbox("Rotate by", options=(90, 180, 270), index=0)

if st.button("🔁 Rotate", type="primary"):
    try:
        indices = parse_page_ranges(ranges_text, total)
    except ValueError as e:
        st.error(str(e))
        st.stop()

    with fitz.open(stream=pdf_bytes, filetype="pdf") as doc:
        for i in indices:
            page = doc[i]
            page.set_rotation((page.rotation + rotation) % 360)
        data = doc.tobytes()

    st.success(f"Rotated {len(indices)} page(s) by {rotation}°.")
    st.download_button(
        "⬇️ Download rotated PDF",
        data=data,
        file_name="rotated.pdf",
        mime="application/pdf",
        type="primary",
    )
