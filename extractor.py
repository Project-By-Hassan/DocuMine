"""
extractor.py — PDF Extraction Utilities for ProDoc Ultra
Author: Hassan Raza
"""

import io
import re
import fitz          # PyMuPDF
import pdfplumber
import pandas as pd
from difflib import SequenceMatcher


def hybrid_extract(file_bytes: bytes) -> str:
    """
    Extract text from a PDF using pdfplumber with layout preservation.
    Falls back gracefully on errors.
    """
    text = ""
    try:
        with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
            for page in pdf.pages:
                raw = page.extract_text(layout=True, x_tolerance=2, y_tolerance=2)
                if raw:
                    # Fix superscript spacing (e.g. x ^2 → x^2)
                    raw = re.sub(r'([a-zA-Z0-9])\s*([\^²³⁴⁵⁶⁷⁸⁹⁰])', r'\1\2', raw)
                    text += raw + "\n\n"
    except Exception as e:
        text = f"[Extraction error: {e}]"
    return text


def extract_tables(file_bytes: bytes) -> list[tuple[str, pd.DataFrame]]:
    """
    Extract all structured tables from a PDF.
    Returns a list of (page_label, DataFrame) tuples.
    """
    tables = []
    try:
        with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
            for i, page in enumerate(pdf.pages):
                for raw_table in page.extract_tables():
                    if raw_table and len(raw_table) > 1:
                        header = raw_table[0]
                        rows = raw_table[1:]
                        # Handle None headers
                        header = [str(h) if h else f"Col{j}" for j, h in enumerate(header)]
                        df = pd.DataFrame(rows, columns=header)
                        tables.append((f"Page {i + 1}", df))
    except Exception:
        pass
    return tables


def extract_images(file_bytes: bytes, origin: str = "unknown") -> list[dict]:
    """
    Extract all embedded images from a PDF.
    Returns a list of image dicts with 'image', 'ext', and 'origin' keys.
    """
    images = []
    try:
        doc = fitz.open(stream=file_bytes, filetype="pdf")
        for page in doc:
            for img_info in page.get_images(full=True):
                xref = img_info[0]
                try:
                    pix = doc.extract_image(xref)
                    if pix and "image" in pix:
                        pix["origin"] = origin
                        images.append(pix)
                except Exception:
                    pass
        doc.close()
    except Exception:
        pass
    return images


def get_page_count(file_bytes: bytes) -> int:
    """Return the number of pages in a PDF."""
    try:
        doc = fitz.open(stream=file_bytes, filetype="pdf")
        count = len(doc)
        doc.close()
        return count
    except Exception:
        return 0


def compare_texts(text_a: str, text_b: str) -> dict:
    """
    Compare two text blobs and return similarity metrics.
    """
    similarity = SequenceMatcher(None, text_a, text_b).ratio()
    words_a = set(text_a.lower().split())
    words_b = set(text_b.lower().split())
    return {
        "similarity": round(similarity * 100, 1),
        "common_words": len(words_a & words_b),
        "words_only_a": len(words_a - words_b),
        "words_only_b": len(words_b - words_a),
    }
