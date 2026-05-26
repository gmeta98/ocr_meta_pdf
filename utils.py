"""Shared helpers for the Meta Translations PDF Editor pages."""
from __future__ import annotations

import io
import re
from collections.abc import Iterable

import fitz  # PyMuPDF
import streamlit as st

APP_NAME = "Meta Translations - PDF Editor"

_SIDEBAR_CSS = """
<style>
/* Slightly enlarge sidebar page-nav titles */
section[data-testid="stSidebar"] [data-testid="stSidebarNav"] a,
section[data-testid="stSidebar"] [data-testid="stSidebarNav"] a span,
section[data-testid="stSidebar"] [data-testid="stSidebarNavLink"],
section[data-testid="stSidebar"] [data-testid="stSidebarNavLink"] span,
section[data-testid="stSidebar"] ul[data-testid="stSidebarNavItems"] li a span {
    font-size: 1.05rem !important;
    font-weight: 500 !important;
}
</style>
"""


def inject_sidebar_css() -> None:
    """Apply the shared sidebar styling. Call once per page (after set_page_config)."""
    st.markdown(_SIDEBAR_CSS, unsafe_allow_html=True)


def page_header(title: str, icon: str = "📄") -> None:
    """Render the page H1 + caption. set_page_config is handled by the entry script."""
    st.title(f"{icon} {title}")
    st.caption(APP_NAME)


def pdf_page_count(pdf_bytes: bytes) -> int:
    with fitz.open(stream=pdf_bytes, filetype="pdf") as doc:
        return doc.page_count


def parse_page_ranges(spec: str, total: int) -> list[int]:
    """Parse '1-3, 5, 7-10' (1-based, inclusive) into a sorted unique list of 0-based indices.

    Empty spec returns all pages. Raises ValueError on invalid input.
    """
    spec = (spec or "").strip()
    if not spec:
        return list(range(total))

    pages: set[int] = set()
    tokens = re.split(r"[,\s]+", spec)
    for token in tokens:
        if not token:
            continue
        if "-" in token:
            start_str, end_str = token.split("-", 1)
            start = int(start_str)
            end = int(end_str)
            if start < 1 or end < 1 or start > total or end > total:
                raise ValueError(f"Range {token} is outside 1..{total}")
            if start > end:
                start, end = end, start
            pages.update(range(start - 1, end))
        else:
            p = int(token)
            if p < 1 or p > total:
                raise ValueError(f"Page {p} is outside 1..{total}")
            pages.add(p - 1)
    return sorted(pages)


def parse_order(spec: str, total: int) -> list[int]:
    """Parse '3,1,2,4' into a list of 0-based indices.

    Duplicates are allowed (page can appear twice). Missing pages are dropped.
    """
    spec = (spec or "").strip()
    if not spec:
        return list(range(total))

    order: list[int] = []
    for token in re.split(r"[,\s]+", spec):
        if not token:
            continue
        p = int(token)
        if p < 1 or p > total:
            raise ValueError(f"Page {p} is outside 1..{total}")
        order.append(p - 1)
    return order


def render_page_thumbnail(pdf_bytes: bytes, page_idx: int, max_width: int = 240) -> bytes:
    """Render a page to PNG bytes scaled so width <= max_width."""
    with fitz.open(stream=pdf_bytes, filetype="pdf") as doc:
        page = doc[page_idx]
        w = page.rect.width or 1
        scale = max_width / w
        matrix = fitz.Matrix(scale, scale)
        pix = page.get_pixmap(matrix=matrix, alpha=False)
        return pix.tobytes("png")


def doc_to_bytes(doc: fitz.Document) -> bytes:
    """Save a PyMuPDF doc to bytes (no compression changes)."""
    return doc.tobytes()


def indices_to_human(indices: Iterable[int]) -> str:
    """Convert 0-based indices to a human-readable comma list (1-based)."""
    return ", ".join(str(i + 1) for i in indices)


def text_stats(text: str) -> dict[str, int]:
    """Character / word / line counts. Used by OCR and Merge Word pages."""
    stripped = text.replace(" ", "").replace("\t", "").replace("\n", "").replace("\r", "")
    return {
        "chars_with_spaces": len(text),
        "chars_no_spaces": len(stripped),
        "words": len(text.split()),
        "lines": len(text.splitlines()),
    }
