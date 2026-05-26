"""Split a PDF into multiple files (by ranges, every N pages, or single pages)."""
from __future__ import annotations

import io
import zipfile

import fitz
import streamlit as st

from utils import page_header, pdf_page_count, parse_page_ranges

page_header("Split PDF", icon="✂️")
st.write("Split a PDF into multiple files.")

uploaded = st.file_uploader("Upload a PDF", type=["pdf"])
if uploaded is None:
    st.info("Upload a PDF to split.")
    st.stop()

pdf_bytes = uploaded.read()
total = pdf_page_count(pdf_bytes)
st.write(f"**{uploaded.name}** — {total} pages")

mode = st.radio(
    "Split mode",
    options=(
        "By page ranges (one PDF per range)",
        "Every N pages",
        "One PDF per page",
    ),
)


def slice_pdf(start: int, end: int) -> bytes:
    """Inclusive 0-based range."""
    with fitz.open(stream=pdf_bytes, filetype="pdf") as src:
        out = fitz.open()
        out.insert_pdf(src, from_page=start, to_page=end)
        data = out.tobytes()
        out.close()
        return data


outputs: list[tuple[str, bytes]] = []

if mode == "By page ranges (one PDF per range)":
    ranges_text = st.text_input(
        "Ranges (semicolon-separated, e.g. '1-3; 5; 7-10')",
        placeholder="1-3; 5; 7-10",
    )
    if st.button("✂️ Split", type="primary", disabled=not ranges_text.strip()):
        try:
            for r in [r.strip() for r in ranges_text.split(";") if r.strip()]:
                idxs = parse_page_ranges(r, total)
                if not idxs:
                    continue
                start, end = idxs[0], idxs[-1]
                # Build a contiguous slice if the spec was already contiguous,
                # otherwise build a non-contiguous selection by explicit copy.
                if idxs == list(range(start, end + 1)):
                    data = slice_pdf(start, end)
                else:
                    with fitz.open(stream=pdf_bytes, filetype="pdf") as src:
                        new_doc = fitz.open()
                        for i in idxs:
                            new_doc.insert_pdf(src, from_page=i, to_page=i)
                        data = new_doc.tobytes()
                        new_doc.close()
                label = r.replace(" ", "")
                outputs.append((f"split_{label}.pdf", data))
        except ValueError as e:
            st.error(str(e))
            st.stop()

elif mode == "Every N pages":
    n = st.number_input("N (pages per file)", min_value=1, max_value=total, value=1)
    if st.button("✂️ Split", type="primary"):
        for start in range(0, total, n):
            end = min(start + n - 1, total - 1)
            data = slice_pdf(start, end)
            outputs.append((f"split_{start + 1}-{end + 1}.pdf", data))

else:  # One PDF per page
    if st.button("✂️ Split", type="primary"):
        for i in range(total):
            data = slice_pdf(i, i)
            outputs.append((f"page_{i + 1}.pdf", data))

if outputs:
    st.success(f"Created {len(outputs)} file(s).")
    if len(outputs) == 1:
        name, data = outputs[0]
        st.download_button(
            f"⬇️ Download {name}",
            data=data,
            file_name=name,
            mime="application/pdf",
            type="primary",
        )
    else:
        zip_buf = io.BytesIO()
        with zipfile.ZipFile(zip_buf, "w", zipfile.ZIP_DEFLATED) as zf:
            for name, data in outputs:
                zf.writestr(name, data)
        st.download_button(
            f"⬇️ Download all ({len(outputs)} files) as ZIP",
            data=zip_buf.getvalue(),
            file_name="split.zip",
            mime="application/zip",
            type="primary",
        )
        with st.expander("Individual files"):
            for name, data in outputs:
                st.download_button(
                    name, data=data, file_name=name, mime="application/pdf", key=name
                )
