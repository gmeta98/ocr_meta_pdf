"""Merge multiple PDFs into a single file."""
from __future__ import annotations

import fitz
import streamlit as st

from utils import page_header

page_header("Merge PDFs", icon="🔗")
st.write("Upload two or more PDFs. They'll be combined in the order shown below.")

uploaded = st.file_uploader(
    "Upload PDFs", type=["pdf"], accept_multiple_files=True
)
if not uploaded:
    st.info("Upload at least two PDFs to merge.")
    st.stop()
if len(uploaded) < 2:
    st.warning("Add another PDF — at least two files are required.")
    st.stop()

st.subheader("Order")
names = [f.name for f in uploaded]
order_text = st.text_input(
    "Merge order (comma-separated, 1-based)",
    value=",".join(str(i + 1) for i in range(len(uploaded))),
    help=f"Files: {' | '.join(f'{i+1}. {n}' for i, n in enumerate(names))}",
)

try:
    order = [int(x.strip()) - 1 for x in order_text.split(",") if x.strip()]
    if sorted(order) != list(range(len(uploaded))):
        st.warning(
            f"Order must list each of the {len(uploaded)} files exactly once."
        )
        st.stop()
except ValueError:
    st.error("Order must be comma-separated integers.")
    st.stop()

st.write("**Merging in this order:**")
for pos, idx in enumerate(order, start=1):
    st.write(f"{pos}. {names[idx]}")

if st.button("🔗 Merge", type="primary"):
    with st.spinner("Merging..."):
        merged = fitz.open()
        for idx in order:
            data = uploaded[idx].read()
            uploaded[idx].seek(0)
            with fitz.open(stream=data, filetype="pdf") as src:
                merged.insert_pdf(src)
        out_bytes = merged.tobytes()
        total_pages = merged.page_count
        merged.close()
    st.success(f"Merged {len(uploaded)} files into a {total_pages}-page PDF.")
    st.download_button(
        "⬇️ Download merged PDF",
        data=out_bytes,
        file_name="merged.pdf",
        mime="application/pdf",
        type="primary",
    )
