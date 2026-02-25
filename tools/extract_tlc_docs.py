"""Download TLC PDFs and extract text for documentation curation."""
import sys
from pathlib import Path
import requests
import fitz  # pymupdf

BASE_URL = "https://www.nyc.gov/assets/tlc/downloads/pdf"
PDFS = {
    "trip_record_user_guide": "trip_record_user_guide.pdf",
    "dict_yellow": "data_dictionary_trip_records_yellow.pdf",
    "dict_green": "data_dictionary_trip_records_green.pdf",
    "dict_fhv": "data_dictionary_trip_records_fhv.pdf",
    "dict_hvfhs": "data_dictionary_trip_records_hvfhs.pdf",
}

PDF_DIR = Path("._tmp_pdfs")
EXTRACT_DIR = Path("._tmp_extracts")


def download_pdfs():
    PDF_DIR.mkdir(exist_ok=True)
    for name, filename in PDFS.items():
        dest = PDF_DIR / filename
        if dest.exists():
            print(f"  [skip] {filename} already exists")
            continue
        url = f"{BASE_URL}/{filename}"
        print(f"  [download] {url}")
        r = requests.get(url, stream=True, timeout=60)
        r.raise_for_status()
        with open(dest, "wb") as f:
            for chunk in r.iter_content(chunk_size=8192):
                f.write(chunk)
        print(f"  [ok] {dest} ({dest.stat().st_size // 1024} KB)")


def extract_text():
    EXTRACT_DIR.mkdir(exist_ok=True)
    for filename in PDF_DIR.glob("*.pdf"):
        out = EXTRACT_DIR / (filename.stem + ".txt")
        if out.exists():
            print(f"  [skip] {out.name} already exists")
            continue
        print(f"  [extract] {filename.name}")
        doc = fitz.open(filename)
        pages = []
        for i, page in enumerate(doc):
            text = page.get_text()
            if text.strip():
                pages.append(f"--- Page {i+1} ---\n{text}")
        out.write_text("\n".join(pages), encoding="utf-8")
        print(f"  [ok] {out} ({len(pages)} pages)")
        doc.close()


if __name__ == "__main__":
    print("=== Downloading PDFs ===")
    download_pdfs()
    print("\n=== Extracting text ===")
    extract_text()
    print("\nDone.")
