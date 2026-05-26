# Meta Translations - PDF Editor

A multipage Streamlit app bundling OCR and a full PDF toolkit, built on
Tesseract (OCR) and PyMuPDF (PDF manipulation). Everything runs locally —
files never leave your machine.

## Tools

| Page | What it does |
| --- | --- |
| **OCR** | Extract text from PDFs or images in 30 languages (incl. Albanian). Word/character counts and `.docx` export. |
| **Merge PDFs** | Combine multiple PDFs in any order. |
| **Merge Word Docs** | Combine multiple `.docx` files; shows per-file and total character (with/without spaces) and word counts. |
| **Split PDF** | Split by page ranges, every N pages, or one page per file. |
| **Extract Pages** | Pull a subset of pages out as a new PDF. |
| **Reorder Pages** | Rearrange pages by typing a new order. |
| **Rotate Pages** | Rotate selected pages 90° / 180° / 270°. |
| **Delete Pages** | Remove specific pages. |
| **Extract Images** | Pull every embedded image out of a PDF. |
| **PDF → Images** | Render each page as PNG or JPEG. |
| **Images → PDF** | Combine JPG/PNG/etc. into a single PDF. |
| **Watermark** | Stamp a text watermark on every (or selected) page. |
| **Page Numbers** | Add page numbers in any corner. |
| **Encrypt / Decrypt** | Password-protect a PDF or remove its password. |
| **Advanced OCR → Word** | Convert PDFs/images to Word **with layout preserved** (paragraphs, tables, headings). Uses `pdf2docx` for text PDFs; Tesseract + paragraph reconstruction for scans. |

## Supported OCR languages

Albanian, English, Spanish, French, German, Italian, Portuguese, Russian,
Chinese (Simplified), Chinese (Traditional), Japanese, Korean, Arabic, Hindi,
Turkish, Dutch, Polish, Greek, Czech, Swedish, Danish, Norwegian, Finnish,
Hungarian, Romanian, Bulgarian, Croatian, Serbian, Ukrainian, Hebrew.

## System dependencies (macOS)

```bash
brew install tesseract tesseract-lang poppler
```

- `tesseract` — OCR engine
- `tesseract-lang` — all language packs (Albanian = `sqi`)
- `poppler` — required by `pdf2image` to rasterize PDF pages

## Setup

```bash
cd /Users/grejdimeta/Documents/Streamlit_OCR
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## Run

```bash
./run.sh
```

Then open <http://localhost:8502>. Change the port with `PORT=9000 ./run.sh`.

## Deploy to Streamlit Community Cloud

1. **Initialize git and push to GitHub**

   ```bash
   cd /Users/grejdimeta/Documents/Streamlit_OCR
   git init
   git add .
   git commit -m "Initial commit"
   git branch -M main
   git remote add origin https://github.com/<your-username>/<your-repo>.git
   git push -u origin main
   ```

2. **Connect the repo** at <https://share.streamlit.io>

   - Click **New app**
   - Pick your repo + branch (`main`)
   - **Main file path**: `Home.py`
   - Click **Deploy**

3. **What Streamlit Cloud reads automatically**

   - `requirements.txt` — Python deps (incl. `pdf2docx`, `docxcompose`, `pandas`)
   - `packages.txt` — system deps (tesseract + 30 language packs, poppler, DejaVu / Liberation fonts, libgl1)
   - `Home.py` — entry script with `st.navigation()`
   - `Logo.png` — included automatically

4. **Resource notes**

   - Free tier: 1 GB RAM, 1 CPU. Big OCR jobs (50+ pages at 600 DPI) may OOM. Use 200–300 DPI for safety.
   - First build is slow (~5–10 min) because all the tesseract language packs install.

## Project layout

```
Streamlit_OCR/
├── Home.py                  # landing page (entry script)
├── utils.py                 # shared helpers (page-range parser, etc.)
├── pages/
│   ├── 01_OCR.py
│   ├── 02_Merge_PDFs.py
│   ├── 03_Merge_Word_Docs.py
│   ├── 04_Split_PDF.py
│   ├── 05_Extract_Pages.py
│   ├── 06_Reorder_Pages.py
│   ├── 07_Rotate_Pages.py
│   ├── 08_Delete_Pages.py
│   ├── 09_Extract_Images.py
│   ├── 10_PDF_to_Images.py
│   ├── 11_Images_to_PDF.py
│   ├── 12_Watermark.py
│   ├── 13_Page_Numbers.py
│   ├── 14_Encrypt_Decrypt.py
│   ├── 15_Advanced_OCR_to_Word.py
│   └── 99_Readme.py
├── requirements.txt
├── run.sh
└── README.md
```
