"""Meta Translations - PDF Editor: navigation hub (entry script).

This file does not appear in the sidebar — it only declares the page order
and dispatches to the active page via st.navigation. OCR is the default
page that opens on first load.
"""
import io
from pathlib import Path

import streamlit as st
from PIL import Image, ImageDraw, ImageFont

from utils import APP_NAME, inject_sidebar_css

LOGO_PATH = Path(__file__).parent / "Logo.png"
BRAND_TEXT = " META TRANSLATIONS"


@st.cache_data(show_spinner=False)
def build_branded_logo(logo_path: str, text: str) -> bytes:
    """Compose Logo.png + brand text into a single PNG sized for st.logo."""
    logo = Image.open(logo_path).convert("RGBA")
    height = logo.size[1]
    font_px = int(height * 0.55)

    # macOS first, then common Linux paths (Streamlit Cloud / Debian / Ubuntu)
    font = None
    for candidate in (
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
        "/System/Library/Fonts/Helvetica.ttc",
        "/System/Library/Fonts/Supplemental/Arial.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    ):
        try:
            font = ImageFont.truetype(candidate, font_px)
            break
        except OSError:
            continue
    if font is None:
        font = ImageFont.load_default()

    bbox = ImageDraw.Draw(Image.new("RGBA", (1, 1))).textbbox((0, 0), text, font=font)
    text_w = bbox[2] - bbox[0]
    text_h = bbox[3] - bbox[1]

    gap = int(height * 0.12)
    total_w = logo.size[0] + gap + text_w + 4
    canvas = Image.new("RGBA", (total_w, height), (0, 0, 0, 0))
    canvas.paste(logo, (0, 0), logo)
    text_y = (height - text_h) // 2 - bbox[1]
    ImageDraw.Draw(canvas).text(
        (logo.size[0] + gap, text_y), text, fill=(255, 255, 255, 255), font=font
    )

    out = io.BytesIO()
    canvas.save(out, format="PNG")
    return out.getvalue()


st.set_page_config(
    page_title=APP_NAME,
    page_icon=str(LOGO_PATH) if LOGO_PATH.exists() else "📄",
    layout="wide",
)
if LOGO_PATH.exists():
    st.logo(build_branded_logo(str(LOGO_PATH), BRAND_TEXT), size="small")
inject_sidebar_css()

PAGES = [
    st.Page("pages/01_OCR.py", title="OCR", icon="🔤", default=True),
    st.Page("pages/02_Merge_PDFs.py", title="Merge PDFs", icon="🔗"),
    st.Page("pages/03_Merge_Word_Docs.py", title="Merge Word Docs", icon="📝"),
    st.Page("pages/04_Split_PDF.py", title="Split PDF", icon="✂️"),
    st.Page("pages/05_Extract_Pages.py", title="Extract Pages", icon="📤"),
    st.Page("pages/06_Reorder_Pages.py", title="Reorder Pages", icon="🔀"),
    st.Page("pages/07_Rotate_Pages.py", title="Rotate Pages", icon="🔁"),
    st.Page("pages/08_Delete_Pages.py", title="Delete Pages", icon="🗑️"),
    st.Page("pages/09_Extract_Images.py", title="Extract Images", icon="🖼️"),
    st.Page("pages/10_PDF_to_Images.py", title="PDF → Images", icon="🖨️"),
    st.Page("pages/11_Images_to_PDF.py", title="Images → PDF", icon="📥"),
    st.Page("pages/12_Watermark.py", title="Watermark", icon="💧"),
    st.Page("pages/13_Page_Numbers.py", title="Page Numbers", icon="🔢"),
    st.Page("pages/14_Encrypt_Decrypt.py", title="Encrypt / Decrypt", icon="🔐"),
    st.Page(
        "pages/15_Advanced_OCR_to_Word.py",
        title="Advanced OCR → Word",
        icon="🧬",
    ),
    st.Page("pages/99_Readme.py", title="#readme", icon="📖"),
]

pg = st.navigation(PAGES)
pg.run()
