"""OCR page: extract text from PDFs & images in 30 languages incl. Albanian."""
from __future__ import annotations

import io
from pathlib import Path

import fitz
import pdfplumber
import pytesseract
import streamlit as st
from docx import Document
from docx.shared import Pt
from pdf2image import convert_from_bytes
from PIL import Image

from utils import page_header

PDF_EXTS = {"pdf"}
IMAGE_EXTS = {"jpg", "jpeg", "png", "tif", "tiff", "bmp", "webp"}

LANGUAGES: dict[str, str] = {
    "sqi": "Albanian",
    "eng": "English",
    "spa": "Spanish",
    "fra": "French",
    "deu": "German",
    "ita": "Italian",
    "por": "Portuguese",
    "rus": "Russian",
    "chi_sim": "Chinese (Simplified)",
    "chi_tra": "Chinese (Traditional)",
    "jpn": "Japanese",
    "kor": "Korean",
    "ara": "Arabic",
    "hin": "Hindi",
    "tur": "Turkish",
    "nld": "Dutch",
    "pol": "Polish",
    "ell": "Greek",
    "ces": "Czech",
    "swe": "Swedish",
    "dan": "Danish",
    "nor": "Norwegian",
    "fin": "Finnish",
    "hun": "Hungarian",
    "ron": "Romanian",
    "bul": "Bulgarian",
    "hrv": "Croatian",
    "srp": "Serbian",
    "ukr": "Ukrainian",
    "heb": "Hebrew",
}
NAME_TO_CODE = {v: k for k, v in LANGUAGES.items()}


def extract_text_native(pdf_bytes: bytes) -> tuple[str, list[str]]:
    pages: list[str] = []
    with pdfplumber.open(io.BytesIO(pdf_bytes)) as pdf:
        for page in pdf.pages:
            pages.append(page.extract_text() or "")
    return "\n\n".join(pages), pages


def extract_text_ocr(
    pdf_bytes: bytes,
    lang_codes: list[str],
    dpi: int,
    progress_cb=None,
) -> tuple[str, list[str]]:
    images: list[Image.Image] = convert_from_bytes(pdf_bytes, dpi=dpi)
    lang_arg = "+".join(lang_codes) if lang_codes else "eng"
    pages: list[str] = []
    total = len(images)
    for idx, image in enumerate(images, start=1):
        text = pytesseract.image_to_string(image, lang=lang_arg)
        pages.append(text)
        if progress_cb is not None:
            progress_cb(idx, total)
    return "\n\n".join(pages), pages


def extract_text_image(image_bytes: bytes, lang_codes: list[str]) -> tuple[str, list[str]]:
    lang_arg = "+".join(lang_codes) if lang_codes else "eng"
    with Image.open(io.BytesIO(image_bytes)) as img:
        if img.mode not in ("RGB", "L"):
            img = img.convert("RGB")
        text = pytesseract.image_to_string(img, lang=lang_arg)
    return text, [text]


def has_text_layer(pdf_bytes: bytes) -> bool:
    with fitz.open(stream=pdf_bytes, filetype="pdf") as doc:
        for page in doc:
            if page.get_text().strip():
                return True
    return False


def count_stats(text: str) -> dict[str, int]:
    return {
        "chars_with_spaces": len(text),
        "chars_no_spaces": len(
            text.replace(" ", "").replace("\t", "").replace("\n", "").replace("\r", "")
        ),
        "words": len(text.split()),
        "lines": len(text.splitlines()),
    }


def build_docx(pages: list[str], source_name: str) -> bytes:
    doc = Document()
    style = doc.styles["Normal"]
    style.font.name = "Calibri"
    style.font.size = Pt(11)
    doc.add_heading(f"OCR Output — {source_name}", level=1)
    multi_page = len(pages) > 1
    for idx, page_text in enumerate(pages, start=1):
        if multi_page:
            doc.add_heading(f"Page {idx}", level=2)
        for paragraph in (page_text or "").split("\n"):
            doc.add_paragraph(paragraph)
        if idx < len(pages):
            doc.add_page_break()
    buffer = io.BytesIO()
    doc.save(buffer)
    return buffer.getvalue()


page_header("OCR — Extract Text", icon="🔤")
st.write(
    "Upload a PDF or image, choose the languages, and extract text. "
    "Word/character counts and a downloadable `.docx` are produced automatically."
)

with st.sidebar:
    st.header("OCR settings")
    default_langs = ["Albanian", "English"]
    selected_names = st.multiselect(
        "Languages (combine multiple for mixed documents)",
        options=list(LANGUAGES.values()),
        default=default_langs,
    )
    selected_codes = [NAME_TO_CODE[n] for n in selected_names]
    mode = st.radio(
        "Extraction mode (PDFs only)",
        options=("Auto", "OCR only", "Native text only"),
        help=(
            "Auto: text layer if present, OCR otherwise. "
            "Images always use OCR."
        ),
    )
    dpi = st.slider("OCR DPI", 150, 600, 300, 50)

uploaded = st.file_uploader(
    "Upload a PDF or image", type=sorted(PDF_EXTS | IMAGE_EXTS)
)
if uploaded is None:
    st.info("Upload a PDF or image (JPG, PNG, TIFF, BMP, WebP) to start.")
    st.stop()

if not selected_codes:
    st.warning("Pick at least one language in the sidebar.")
    st.stop()

file_bytes = uploaded.read()
source_name = Path(uploaded.name).stem
ext = Path(uploaded.name).suffix.lower().lstrip(".")
is_pdf = ext in PDF_EXTS

if not is_pdf:
    use_ocr = True
elif mode == "OCR only":
    use_ocr = True
elif mode == "Native text only":
    use_ocr = False
else:
    use_ocr = not has_text_layer(file_bytes)

with st.status(
    "Running OCR..." if use_ocr else "Reading text layer...", expanded=True
) as status:
    try:
        if not is_pdf:
            full_text, pages = extract_text_image(file_bytes, selected_codes)
        elif use_ocr:
            progress_bar = st.progress(0.0, text="Starting OCR...")

            def _update(done: int, total: int) -> None:
                progress_bar.progress(done / total, text=f"OCR page {done}/{total}")

            full_text, pages = extract_text_ocr(
                file_bytes, selected_codes, dpi, progress_cb=_update
            )
            progress_bar.empty()
        else:
            full_text, pages = extract_text_native(file_bytes)
    except Exception as exc:  # noqa: BLE001
        status.update(label="Extraction failed", state="error")
        st.exception(exc)
        st.stop()

    if is_pdf and mode == "Auto" and not full_text.strip() and not use_ocr:
        status.update(label="Native text empty — falling back to OCR")
        progress_bar = st.progress(0.0, text="Starting OCR...")

        def _update(done: int, total: int) -> None:
            progress_bar.progress(done / total, text=f"OCR page {done}/{total}")

        full_text, pages = extract_text_ocr(
            file_bytes, selected_codes, dpi, progress_cb=_update
        )
        progress_bar.empty()

    status.update(label="Done", state="complete")

stats = count_stats(full_text)

st.subheader("Statistics")
c1, c2, c3, c4 = st.columns(4)
c1.metric("Characters (with spaces)", f"{stats['chars_with_spaces']:,}")
c2.metric("Characters (no spaces)", f"{stats['chars_no_spaces']:,}")
c3.metric("Words", f"{stats['words']:,}")
c4.metric("Pages", f"{len(pages):,}")

st.subheader("Extracted text")
tab_full, tab_pages = st.tabs(["Full text", "By page"])
with tab_full:
    st.text_area("Text", value=full_text, height=400, label_visibility="collapsed")
with tab_pages:
    for idx, page_text in enumerate(pages, start=1):
        with st.expander(f"Page {idx} ({len(page_text):,} chars)"):
            st.text(page_text or "[empty]")

st.subheader("Downloads")
d1, d2 = st.columns(2)
with d1:
    st.download_button(
        "⬇️ Download .txt",
        data=full_text.encode("utf-8"),
        file_name=f"{source_name}.txt",
        mime="text/plain",
        use_container_width=True,
    )
with d2:
    docx_bytes = build_docx(pages, source_name)
    st.download_button(
        "⬇️ Download .docx (Word)",
        data=docx_bytes,
        file_name=f"{source_name}.docx",
        mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        use_container_width=True,
    )
