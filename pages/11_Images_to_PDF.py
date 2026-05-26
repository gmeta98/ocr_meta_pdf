"""Combine images (JPG/PNG/etc.) into a single PDF."""
from __future__ import annotations

import io
from pathlib import Path

import fitz
import streamlit as st
from PIL import Image

from utils import page_header

page_header("Images → PDF", icon="📥")
st.write("Combine multiple images into a single PDF. One image per page.")

uploaded = st.file_uploader(
    "Upload images",
    type=["jpg", "jpeg", "png", "tif", "tiff", "bmp", "webp"],
    accept_multiple_files=True,
)
if not uploaded:
    st.info("Upload one or more images.")
    st.stop()

st.write(f"**{len(uploaded)} image(s)** — listed in upload order")

order_text = st.text_input(
    "Order (comma-separated 1-based indices)",
    value=",".join(str(i + 1) for i in range(len(uploaded))),
    help=" | ".join(f"{i+1}. {u.name}" for i, u in enumerate(uploaded)),
)

page_size = st.selectbox(
    "Page size",
    options=("Match image size", "A4 (portrait)", "Letter (portrait)"),
)

if st.button("📥 Build PDF", type="primary"):
    try:
        order = [int(x.strip()) - 1 for x in order_text.split(",") if x.strip()]
    except ValueError:
        st.error("Order must be comma-separated integers.")
        st.stop()

    doc = fitz.open()
    # Page sizes in points (1 inch = 72 pt)
    if page_size == "A4 (portrait)":
        target = (595, 842)
    elif page_size == "Letter (portrait)":
        target = (612, 792)
    else:
        target = None

    for idx in order:
        if idx < 0 or idx >= len(uploaded):
            continue
        u = uploaded[idx]
        u.seek(0)
        img_bytes = u.read()
        # Normalize via PIL: convert to RGB JPEG so fitz can embed cleanly
        with Image.open(io.BytesIO(img_bytes)) as im:
            if im.mode not in ("RGB", "L"):
                im = im.convert("RGB")
            w_px, h_px = im.size
            buf = io.BytesIO()
            im.save(buf, format="JPEG", quality=92)
            jpeg_bytes = buf.getvalue()

        if target is None:
            page_w, page_h = w_px, h_px
            rect = fitz.Rect(0, 0, page_w, page_h)
        else:
            page_w, page_h = target
            scale = min(page_w / w_px, page_h / h_px)
            draw_w = w_px * scale
            draw_h = h_px * scale
            x0 = (page_w - draw_w) / 2
            y0 = (page_h - draw_h) / 2
            rect = fitz.Rect(x0, y0, x0 + draw_w, y0 + draw_h)

        page = doc.new_page(width=page_w, height=page_h)
        page.insert_image(rect, stream=jpeg_bytes)

    data = doc.tobytes()
    doc.close()

    st.success(f"Created PDF with {len(order)} page(s).")
    st.download_button(
        "⬇️ Download PDF",
        data=data,
        file_name="images.pdf",
        mime="application/pdf",
        type="primary",
    )
