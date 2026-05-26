"""Readme / overview page — sits at the end of the sidebar."""
import streamlit as st

from utils import APP_NAME

st.title(f"📖 {APP_NAME}")
st.caption("A unified PDF & translation toolkit.")

st.markdown(
    """
Pick a tool from the **sidebar** on the left.

### Available tools

| Tool | What it does |
| --- | --- |
| **OCR** | Extract text from PDFs or images in 30 languages (incl. Albanian). Word/char counts + `.docx` export. |
| **Merge PDFs** | Combine multiple PDFs into one in any order. |
| **Merge Word Docs** | Combine multiple `.docx` files into one with per-file + total character/word counts. |
| **Split PDF** | Split a PDF by page ranges, every N pages, or into single pages. |
| **Extract Pages** | Pull a subset of pages out as a new PDF. |
| **Reorder Pages** | Rearrange pages by typing a new order. |
| **Rotate Pages** | Rotate selected pages 90° / 180° / 270°. |
| **Delete Pages** | Remove specific pages from a PDF. |
| **Extract Images** | Pull every embedded image out of a PDF. |
| **PDF → Images** | Render each page as a PNG or JPEG. |
| **Images → PDF** | Combine JPGs / PNGs into a single PDF. |
| **Watermark** | Add a text watermark to every (or selected) page. |
| **Page Numbers** | Stamp page numbers onto a PDF. |
| **Encrypt / Decrypt** | Password-protect a PDF or remove its password. |
| **Advanced OCR → Word** | Convert PDFs / images to Word **with preserved layout** (paragraphs, tables, headings). |
"""
)

st.divider()
st.caption(
    "All processing happens locally on this machine — files never leave your computer."
)
