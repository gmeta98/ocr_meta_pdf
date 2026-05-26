"""Extract a subset of pages from a PDF into a new PDF."""
from __future__ import annotations

import fitz
import streamlit as st

from utils import page_header, parse_page_ranges, pdf_page_count

page_header("Extract Pages", icon="📤")
st.write("Pull a subset of pages out of a PDF as a new file.")

uploaded = st.file_uploader("Upload a PDF", type=["pdf"])
if uploaded is None:
    st.info("Upload a PDF.")
    st.stop()

pdf_bytes = uploaded.read()
total = pdf_page_count(pdf_bytes)
st.write(f"**{uploaded.name}** — {total} pages")

ranges_text = st.text_input(
    "Pages to extract (e.g. '1-3, 5, 7-10')",
    placeholder="1-3, 5, 7-10",
)

if st.button("📤 Extract", type="primary", disabled=not ranges_text.strip()):
    try:
        indices = parse_page_ranges(ranges_text, total)
    except ValueError as e:
        st.error(str(e))
        st.stop()
    if not indices:
        st.warning("No pages selected.")
        st.stop()

    with fitz.open(stream=pdf_bytes, filetype="pdf") as src:
        out = fitz.open()
        for i in indices:
            out.insert_pdf(src, from_page=i, to_page=i)
        data = out.tobytes()
        out.close()

    st.success(f"Extracted {len(indices)} page(s).")
    st.download_button(
        "⬇️ Download extracted PDF",
        data=data,
        file_name="extracted.pdf",
        mime="application/pdf",
        type="primary",
    )
