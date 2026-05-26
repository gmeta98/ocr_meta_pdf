"""Render each page of a PDF as a PNG or JPEG."""
from __future__ import annotations

import io
import zipfile

import fitz
import streamlit as st

from utils import page_header, parse_page_ranges, pdf_page_count

page_header("PDF → Images", icon="🖨️")
st.write("Render PDF pages as PNG or JPEG images.")

uploaded = st.file_uploader("Upload a PDF", type=["pdf"])
if uploaded is None:
    st.info("Upload a PDF.")
    st.stop()

pdf_bytes = uploaded.read()
total = pdf_page_count(pdf_bytes)
st.write(f"**{uploaded.name}** — {total} pages")

c1, c2, c3 = st.columns(3)
with c1:
    fmt = st.selectbox("Format", options=("PNG", "JPEG"))
with c2:
    dpi = st.slider("DPI", 72, 600, 200, 1)
with c3:
    ranges_text = st.text_input("Pages (blank = all)", placeholder="1-3, 5")

if st.button("🖨️ Render", type="primary"):
    try:
        indices = parse_page_ranges(ranges_text, total)
    except ValueError as e:
        st.error(str(e))
        st.stop()

    scale = dpi / 72
    matrix = fitz.Matrix(scale, scale)
    ext = "png" if fmt == "PNG" else "jpg"
    outputs: list[tuple[str, bytes]] = []
    with fitz.open(stream=pdf_bytes, filetype="pdf") as doc:
        for i in indices:
            pix = doc[i].get_pixmap(matrix=matrix, alpha=(fmt == "PNG"))
            if fmt == "PNG":
                data = pix.tobytes("png")
            else:
                data = pix.tobytes("jpeg", jpg_quality=92)
            outputs.append((f"page_{i + 1}.{ext}", data))

    st.success(f"Rendered {len(outputs)} image(s) at {dpi} DPI.")

    preview_cols = st.columns(3)
    for i, (name, data) in enumerate(outputs[:9]):
        with preview_cols[i % 3]:
            st.image(data, caption=name, use_container_width=True)

    if len(outputs) == 1:
        name, data = outputs[0]
        mime = "image/png" if fmt == "PNG" else "image/jpeg"
        st.download_button(
            f"⬇️ Download {name}",
            data=data,
            file_name=name,
            mime=mime,
            type="primary",
        )
    else:
        zip_buf = io.BytesIO()
        with zipfile.ZipFile(zip_buf, "w", zipfile.ZIP_DEFLATED) as zf:
            for name, data in outputs:
                zf.writestr(name, data)
        st.download_button(
            f"⬇️ Download all {len(outputs)} images (ZIP)",
            data=zip_buf.getvalue(),
            file_name="pdf_images.zip",
            mime="application/zip",
            type="primary",
        )
