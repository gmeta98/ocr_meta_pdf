"""Stamp page numbers onto a PDF."""
from __future__ import annotations

import fitz
import streamlit as st

from utils import page_header, pdf_page_count

page_header("Page Numbers", icon="🔢")
st.write("Add page numbers to a PDF.")

uploaded = st.file_uploader("Upload a PDF", type=["pdf"])
if uploaded is None:
    st.info("Upload a PDF.")
    st.stop()

pdf_bytes = uploaded.read()
total = pdf_page_count(pdf_bytes)
st.write(f"**{uploaded.name}** — {total} pages")

c1, c2 = st.columns(2)
with c1:
    fmt = st.selectbox(
        "Format",
        options=("{n}", "{n} / {total}", "Page {n}", "Page {n} of {total}"),
    )
    position = st.selectbox(
        "Position",
        options=(
            "Bottom center",
            "Bottom right",
            "Bottom left",
            "Top center",
            "Top right",
            "Top left",
        ),
    )
with c2:
    start_at = st.number_input("Start numbering at", min_value=1, value=1)
    size = st.slider("Font size", 6, 36, 10, 1)
    margin = st.slider("Margin (pt)", 12, 72, 24, 2)
    color_hex = st.color_picker("Color", "#000000")


def hex_to_rgb01(h: str) -> tuple[float, float, float]:
    h = h.lstrip("#")
    return (int(h[0:2], 16) / 255, int(h[2:4], 16) / 255, int(h[4:6], 16) / 255)


if st.button("🔢 Add page numbers", type="primary"):
    color = hex_to_rgb01(color_hex)
    with fitz.open(stream=pdf_bytes, filetype="pdf") as doc:
        for idx, page in enumerate(doc):
            n = idx + start_at
            label = fmt.format(n=n, total=total + start_at - 1)
            text_w = fitz.get_text_length(label, fontname="helv", fontsize=size)
            rect = page.rect
            if "right" in position.lower():
                x = rect.width - margin - text_w
            elif "left" in position.lower():
                x = margin
            else:  # center
                x = (rect.width - text_w) / 2
            if position.startswith("Top"):
                y = margin + size
            else:
                y = rect.height - margin
            page.insert_text(
                fitz.Point(x, y),
                label,
                fontname="helv",
                fontsize=size,
                color=color,
            )
        data = doc.tobytes()

    st.success(f"Numbered {total} page(s).")
    st.download_button(
        "⬇️ Download numbered PDF",
        data=data,
        file_name="numbered.pdf",
        mime="application/pdf",
        type="primary",
    )
