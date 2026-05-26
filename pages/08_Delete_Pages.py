"""Delete pages from a PDF."""
from __future__ import annotations

import fitz
import streamlit as st

from utils import page_header, parse_page_ranges, pdf_page_count

page_header("Delete Pages", icon="🗑️")
st.write("Remove specific pages from a PDF.")

uploaded = st.file_uploader("Upload a PDF", type=["pdf"])
if uploaded is None:
    st.info("Upload a PDF.")
    st.stop()

pdf_bytes = uploaded.read()
total = pdf_page_count(pdf_bytes)
st.write(f"**{uploaded.name}** — {total} pages")

ranges_text = st.text_input(
    "Pages to delete (e.g. '2, 5-7')",
    placeholder="2, 5-7",
)

if st.button("🗑️ Delete", type="primary", disabled=not ranges_text.strip()):
    try:
        indices = parse_page_ranges(ranges_text, total)
    except ValueError as e:
        st.error(str(e))
        st.stop()
    if not indices:
        st.warning("No pages selected.")
        st.stop()
    if len(indices) >= total:
        st.error("You're trying to delete every page — that would leave an empty PDF.")
        st.stop()

    with fitz.open(stream=pdf_bytes, filetype="pdf") as doc:
        doc.delete_pages(indices)
        data = doc.tobytes()
        kept = doc.page_count

    st.success(f"Deleted {len(indices)} page(s); {kept} remain.")
    st.download_button(
        "⬇️ Download trimmed PDF",
        data=data,
        file_name="trimmed.pdf",
        mime="application/pdf",
        type="primary",
    )
