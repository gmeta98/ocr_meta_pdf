"""Merge multiple Word (.docx) files into one, with character/word stats."""
from __future__ import annotations

import io

import pandas as pd
import streamlit as st
from docx import Document
from docxcompose.composer import Composer

from utils import page_header, text_stats

page_header("Merge Word Docs", icon="📝")
st.write(
    "Upload two or more `.docx` files. They'll be combined in the order you "
    "specify. Character (with and without spaces) and word counts are shown "
    "per file and as a combined total."
)


def docx_text(doc: Document) -> str:
    """Extract all text from a python-docx Document (paragraphs + table cells)."""
    parts: list[str] = []
    for para in doc.paragraphs:
        parts.append(para.text)
    for table in doc.tables:
        for row in table.rows:
            for cell in row.cells:
                parts.append(cell.text)
    return "\n".join(parts)


uploaded = st.file_uploader(
    "Upload .docx files", type=["docx"], accept_multiple_files=True
)
if not uploaded:
    st.info("Upload at least two .docx files.")
    st.stop()
if len(uploaded) < 2:
    st.warning("Add another .docx — at least two files are required.")
    st.stop()

# Per-file stats
rows = []
texts: list[str] = []
file_bytes: list[bytes] = []
for f in uploaded:
    data = f.read()
    f.seek(0)
    file_bytes.append(data)
    try:
        text = docx_text(Document(io.BytesIO(data)))
    except Exception as exc:  # noqa: BLE001
        st.error(f"Failed to read **{f.name}**: {exc}")
        st.stop()
    texts.append(text)
    s = text_stats(text)
    rows.append({
        "File": f.name,
        "Words": s["words"],
        "Chars (w/ spaces)": s["chars_with_spaces"],
        "Chars (no spaces)": s["chars_no_spaces"],
    })

st.subheader("Per-file stats")
df = pd.DataFrame(rows)
st.dataframe(df, use_container_width=True, hide_index=True)

# Combined totals (before merge — same content as merged doc)
combined_text = "\n".join(texts)
totals = text_stats(combined_text)

st.subheader("Combined totals")
c1, c2, c3, c4 = st.columns(4)
c1.metric("Characters (with spaces)", f"{totals['chars_with_spaces']:,}")
c2.metric("Characters (no spaces)", f"{totals['chars_no_spaces']:,}")
c3.metric("Words", f"{totals['words']:,}")
c4.metric("Files", f"{len(uploaded):,}")

# Order + merge options
st.subheader("Merge order")
order_text = st.text_input(
    "Order (comma-separated 1-based indices)",
    value=",".join(str(i + 1) for i in range(len(uploaded))),
    help=" | ".join(f"{i+1}. {u.name}" for i, u in enumerate(uploaded)),
)
add_breaks = st.checkbox("Insert a page break between documents", value=True)

if st.button("📝 Merge", type="primary"):
    try:
        order = [int(x.strip()) - 1 for x in order_text.split(",") if x.strip()]
    except ValueError:
        st.error("Order must be comma-separated integers.")
        st.stop()
    if sorted(order) != list(range(len(uploaded))):
        st.warning(
            f"Order must list each of the {len(uploaded)} files exactly once."
        )
        st.stop()

    with st.spinner("Merging..."):
        master = Document(io.BytesIO(file_bytes[order[0]]))
        composer = Composer(master)
        for idx in order[1:]:
            if add_breaks:
                # Add a page break to the end of the current master before appending
                master.add_page_break()
            composer.append(Document(io.BytesIO(file_bytes[idx])))

        buf = io.BytesIO()
        composer.save(buf)
        merged_bytes = buf.getvalue()

        # Recompute stats from the merged file to verify
        merged_text = docx_text(Document(io.BytesIO(merged_bytes)))
        merged_stats = text_stats(merged_text)

    st.success(
        f"Merged {len(uploaded)} files — "
        f"{merged_stats['words']:,} words, "
        f"{merged_stats['chars_with_spaces']:,} characters."
    )
    st.download_button(
        "⬇️ Download merged .docx",
        data=merged_bytes,
        file_name="merged.docx",
        mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        type="primary",
    )
