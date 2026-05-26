"""Advanced OCR → Word: preserve layout (paragraphs, tables, headings)."""
from __future__ import annotations

import io
import tempfile
from collections import defaultdict
from pathlib import Path

import fitz
import pytesseract
import streamlit as st
from docx import Document
from docx.shared import Pt
from pdf2docx import Converter
from pdf2image import convert_from_bytes
from PIL import Image
from pytesseract import Output

from utils import page_header, text_stats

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


def has_text_layer(pdf_bytes: bytes) -> bool:
    with fitz.open(stream=pdf_bytes, filetype="pdf") as doc:
        for page in doc:
            if page.get_text().strip():
                return True
    return False


def convert_text_pdf_to_docx(pdf_bytes: bytes) -> bytes:
    """Use pdf2docx to convert a text-based PDF directly to Word."""
    with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as f_in:
        f_in.write(pdf_bytes)
        in_path = f_in.name
    out_path = in_path.replace(".pdf", ".docx")
    try:
        cv = Converter(in_path)
        cv.convert(out_path)
        cv.close()
        return Path(out_path).read_bytes()
    finally:
        Path(in_path).unlink(missing_ok=True)
        Path(out_path).unlink(missing_ok=True)


def ocr_page_paragraphs(image: Image.Image, lang_arg: str) -> list[dict]:
    """Run OCR + return paragraphs as dicts with text & avg word height."""
    if image.mode not in ("RGB", "L"):
        image = image.convert("RGB")
    data = pytesseract.image_to_data(image, lang=lang_arg, output_type=Output.DICT)

    n = len(data["text"])
    # Group words by (block_num, par_num); inside each, group by line_num
    grouped: dict[tuple[int, int], dict] = defaultdict(
        lambda: {"lines": defaultdict(list), "heights": []}
    )
    for i in range(n):
        try:
            conf = int(float(data["conf"][i]))
        except (ValueError, TypeError):
            conf = -1
        word = (data["text"][i] or "").strip()
        if not word or conf < 0:
            continue
        key = (data["block_num"][i], data["par_num"][i])
        line_key = data["line_num"][i]
        grouped[key]["lines"][line_key].append(word)
        grouped[key]["heights"].append(data["height"][i])

    paragraphs: list[dict] = []
    for _, info in grouped.items():
        sorted_lines = sorted(info["lines"].items())
        line_texts = [" ".join(words) for _, words in sorted_lines]
        paragraph_text = " ".join(line_texts)
        avg_h = sum(info["heights"]) / len(info["heights"]) if info["heights"] else 0
        paragraphs.append(
            {"text": paragraph_text, "avg_height": avg_h, "lines": line_texts}
        )
    return paragraphs


def build_docx_with_layout(
    pages_paragraphs: list[list[dict]], source_name: str
) -> bytes:
    """Build a Word doc from OCR paragraph data, with heading detection."""
    heights = [
        p["avg_height"]
        for page in pages_paragraphs
        for p in page
        if p["avg_height"]
    ]
    overall_avg = sum(heights) / len(heights) if heights else 0
    heading_threshold = overall_avg * 1.5

    doc = Document()
    style = doc.styles["Normal"]
    style.font.name = "Calibri"
    style.font.size = Pt(11)

    if source_name:
        doc.add_heading(source_name, level=1)

    for page_idx, paragraphs in enumerate(pages_paragraphs):
        if page_idx > 0:
            doc.add_page_break()
        for p in paragraphs:
            text = p["text"].strip()
            if not text:
                continue
            if heading_threshold and p["avg_height"] > heading_threshold:
                doc.add_heading(text, level=2)
            else:
                doc.add_paragraph(text)

    buf = io.BytesIO()
    doc.save(buf)
    return buf.getvalue()


def all_text_from_paragraphs(pages_paragraphs: list[list[dict]]) -> str:
    return "\n\n".join(
        "\n".join(p["text"] for p in page) for page in pages_paragraphs
    )


page_header("Advanced OCR → Word", icon="🧬")
st.write(
    "Convert PDFs or images to **Word with preserved layout**. "
    "Text-based PDFs use [`pdf2docx`](https://pypi.org/project/pdf2docx/) — "
    "paragraphs, tables, images, and fonts are kept. Scanned PDFs / images "
    "fall back to Tesseract OCR with paragraph + heading reconstruction "
    "(best-effort layout)."
)

with st.sidebar:
    st.header("Advanced OCR settings")
    selected_names = st.multiselect(
        "OCR languages (only used for scans / images)",
        options=list(LANGUAGES.values()),
        default=["Albanian", "English"],
    )
    selected_codes = [NAME_TO_CODE[n] for n in selected_names]
    mode_choice = st.radio(
        "Mode",
        options=(
            "Auto (recommended)",
            "Native PDF → Word (pdf2docx)",
            "OCR with layout (Tesseract)",
        ),
        help=(
            "Auto: pdf2docx if a text layer exists, otherwise OCR. "
            "Native: forces pdf2docx (text-based PDFs only). "
            "OCR with layout: forces OCR even on text PDFs, useful for scans "
            "or when you want heading detection from font size."
        ),
    )
    dpi = st.slider(
        "OCR DPI (for scans / images)",
        min_value=150,
        max_value=600,
        value=300,
        step=50,
    )

uploaded = st.file_uploader(
    "Upload a PDF or image", type=sorted(PDF_EXTS | IMAGE_EXTS)
)
if uploaded is None:
    st.info("Upload a PDF or image to start.")
    st.stop()

file_bytes = uploaded.read()
source_name = Path(uploaded.name).stem
ext = Path(uploaded.name).suffix.lower().lstrip(".")
is_pdf = ext in PDF_EXTS

# Decide actual mode
if mode_choice == "Native PDF → Word (pdf2docx)":
    if not is_pdf:
        st.error("pdf2docx only works on PDFs. Upload a PDF or switch mode.")
        st.stop()
    actual_mode = "pdf2docx"
elif mode_choice == "OCR with layout (Tesseract)":
    if not selected_codes:
        st.warning("Pick at least one OCR language in the sidebar.")
        st.stop()
    actual_mode = "ocr"
else:  # Auto
    if is_pdf and has_text_layer(file_bytes):
        actual_mode = "pdf2docx"
    else:
        if not selected_codes:
            st.warning("Pick at least one OCR language in the sidebar.")
            st.stop()
        actual_mode = "ocr"

st.caption(
    f"Using **{'pdf2docx' if actual_mode == 'pdf2docx' else 'OCR with layout'}** "
    f"({'text layer detected' if actual_mode == 'pdf2docx' else 'scan/image path'})."
)

with st.status("Converting...", expanded=True) as status:
    if actual_mode == "pdf2docx":
        try:
            docx_bytes = convert_text_pdf_to_docx(file_bytes)
        except Exception as exc:  # noqa: BLE001
            status.update(label="pdf2docx failed", state="error")
            st.exception(exc)
            st.stop()

        # Compute stats from the produced docx
        d = Document(io.BytesIO(docx_bytes))
        text_parts: list[str] = []
        for para in d.paragraphs:
            text_parts.append(para.text)
        for table in d.tables:
            for row in table.rows:
                for cell in row.cells:
                    text_parts.append(cell.text)
        full_text = "\n".join(text_parts)
        n_pages = "?"
        try:
            with fitz.open(stream=file_bytes, filetype="pdf") as src:
                n_pages = src.page_count
        except Exception:  # noqa: BLE001
            pass

        status.update(label="Done", state="complete")

    else:  # OCR with layout
        lang_arg = "+".join(selected_codes) if selected_codes else "eng"
        if is_pdf:
            images: list[Image.Image] = convert_from_bytes(file_bytes, dpi=dpi)
        else:
            images = [Image.open(io.BytesIO(file_bytes))]

        progress = st.progress(0.0, text="Starting OCR...")
        pages_paragraphs: list[list[dict]] = []
        for idx, image in enumerate(images, start=1):
            paragraphs = ocr_page_paragraphs(image, lang_arg)
            pages_paragraphs.append(paragraphs)
            progress.progress(idx / len(images), text=f"OCR page {idx}/{len(images)}")
        progress.empty()

        docx_bytes = build_docx_with_layout(pages_paragraphs, source_name)
        full_text = all_text_from_paragraphs(pages_paragraphs)
        n_pages = len(images)
        status.update(label="Done", state="complete")

stats = text_stats(full_text)

st.subheader("Statistics")
c1, c2, c3, c4 = st.columns(4)
c1.metric("Characters (with spaces)", f"{stats['chars_with_spaces']:,}")
c2.metric("Characters (no spaces)", f"{stats['chars_no_spaces']:,}")
c3.metric("Words", f"{stats['words']:,}")
c4.metric("Pages", n_pages if isinstance(n_pages, str) else f"{n_pages:,}")

st.subheader("Preview (extracted text)")
st.text_area(
    "Text preview",
    value=full_text[:8000] + ("\n\n…(truncated)" if len(full_text) > 8000 else ""),
    height=300,
    label_visibility="collapsed",
)

st.subheader("Download")
st.download_button(
    "⬇️ Download .docx (layout preserved)",
    data=docx_bytes,
    file_name=f"{source_name}.docx",
    mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    type="primary",
    use_container_width=True,
)
