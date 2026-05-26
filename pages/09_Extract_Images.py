"""Extract all embedded images from a PDF."""
from __future__ import annotations

import io
import zipfile

import fitz
import streamlit as st

from utils import page_header

page_header("Extract Images", icon="🖼️")
st.write("Pull every embedded image out of a PDF.")

uploaded = st.file_uploader("Upload a PDF", type=["pdf"])
if uploaded is None:
    st.info("Upload a PDF.")
    st.stop()

pdf_bytes = uploaded.read()

if st.button("🖼️ Extract images", type="primary"):
    images: list[tuple[str, bytes]] = []
    with fitz.open(stream=pdf_bytes, filetype="pdf") as doc:
        seen_xrefs: set[int] = set()
        for page_idx, page in enumerate(doc, start=1):
            for img_idx, info in enumerate(page.get_images(full=True), start=1):
                xref = info[0]
                if xref in seen_xrefs:
                    continue
                seen_xrefs.add(xref)
                try:
                    img = doc.extract_image(xref)
                except Exception:  # noqa: BLE001
                    continue
                ext = img.get("ext", "png")
                data = img["image"]
                name = f"page{page_idx}_img{img_idx}.{ext}"
                images.append((name, data))

    if not images:
        st.info("No embedded images found.")
        st.stop()

    st.success(f"Found {len(images)} image(s).")

    cols = st.columns(4)
    for i, (name, data) in enumerate(images[:24]):
        with cols[i % 4]:
            try:
                st.image(data, caption=name, use_container_width=True)
            except Exception:  # noqa: BLE001
                st.write(name)
    if len(images) > 24:
        st.caption(f"... and {len(images) - 24} more (in the ZIP below)")

    zip_buf = io.BytesIO()
    with zipfile.ZipFile(zip_buf, "w", zipfile.ZIP_DEFLATED) as zf:
        for name, data in images:
            zf.writestr(name, data)
    st.download_button(
        f"⬇️ Download all {len(images)} images (ZIP)",
        data=zip_buf.getvalue(),
        file_name="images.zip",
        mime="application/zip",
        type="primary",
    )
