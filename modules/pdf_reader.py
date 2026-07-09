"""
pdf_reader.py

Handles PDF upload and text extraction using pypdf.
"""

from typing import Union, BinaryIO
from pypdf import PdfReader
from io import BytesIO
from pypdf import PdfReader


class PDFReadError(Exception):
    """Raised when a PDF file cannot be read or processed."""
    pass


from io import BytesIO
from pypdf import PdfReader

def extract_text_from_pdf(file):
    try:
        # Revenir au début du fichier
        file.seek(0)

        # Lire le contenu
        pdf_bytes = file.read()

        # Créer un flux mémoire
        pdf_stream = BytesIO(pdf_bytes)

        # Ouvrir le PDF
        reader = PdfReader(pdf_stream)

    except Exception as exc:
        raise PDFReadError(f"Unable to open PDF file: {exc}") from exc

    if len(reader.pages) == 0:
        raise PDFReadError("The PDF file contains no pages.")

    extracted_text = []

    for page_number, page in enumerate(reader.pages, start=1):
        try:
            page_text = page.extract_text()
            if page_text:
                extracted_text.append(page_text)
        except Exception as exc:
            print(f"Warning: could not extract text from page {page_number}: {exc}")
            continue

    full_text = "\n".join(extracted_text).strip()

    # ← Cette partie reste exactement comme elle est
    if not full_text:
        raise PDFReadError(
            "No extractable text was found in this PDF (it may be a scanned/image-only document)."
        )

    return full_text