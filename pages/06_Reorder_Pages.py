"""Reorder the pages of a PDF."""
from __future__ import annotations

import fitz
import streamlit as st

from utils import page_header, parse_order, pdf_page_count

page_header("Reorder Pages", icon="🔀")
st.write("Rearrange a PDF's pages by typing a new order.")

uploaded = st.file_uploader("Upload a PDF", type=["pdf"])
if uploaded is None:
    st.info("Upload a PDF.")
    st.stop()

pdf_bytes = uploaded.read()
total = pdf_page_count(pdf_bytes)
st.write(f"**{uploaded.name}** — {total} pages")

default_order = ",".join(str(i) for i in range(1, total + 1))
order_text = st.text_area(
    "New order (comma-separated, 1-based). Duplicates allowed; missing pages are dropped.",
    value=default_order,
    height=80,
)

if st.button("🔀 Reorder", type="primary"):
    try:
        order = parse_order(order_text, total)
    except ValueError as e:
        st.error(str(e))
        st.stop()
    if not order:
        st.warning("Order is empty.")
        st.stop()

    with fitz.open(stream=pdf_bytes, filetype="pdf") as src:
        out = fitz.open()
        for i in order:
            out.insert_pdf(src, from_page=i, to_page=i)
        data = out.tobytes()
        out.close()

    st.success(f"Reordered to {len(order)} page(s).")
    st.download_button(
        "⬇️ Download reordered PDF",
        data=data,
        file_name="reordered.pdf",
        mime="application/pdf",
        type="primary",
    )
