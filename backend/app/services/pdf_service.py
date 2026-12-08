import io
from typing import List, Tuple
import fitz  # PyMuPDF
from PIL import Image

try:
    import pytesseract
except ImportError:
    pytesseract = None


def extract_pdf_text(file_bytes: bytes) -> Tuple[str, List[str], int, str]:
    """
    Extract text from PDF using PyMuPDF.
    Falls back to OCR (pytesseract) for scanned pages with no selectable text.
    Returns: (full_text, page_texts, page_count, extraction_method)
    """
    doc = fitz.open(stream=file_bytes, filetype="pdf")
    page_texts: List[str] = []
    used_ocr = False

    for page in doc:
        text = page.get_text("text").strip()
        if not text and pytesseract is not None:
            try:
                pix = page.get_pixmap(dpi=200)
                img = Image.open(io.BytesIO(pix.tobytes("png")))
                ocr_text = pytesseract.image_to_string(img).strip()
                if ocr_text:
                    text = ocr_text
                    used_ocr = True
            except Exception:
                # Tesseract binary may not be installed on host; keep empty text gracefully
                pass
        page_texts.append(text)

    page_count = len(doc)
    doc.close()
    full_text = "\n\n".join(page_texts)
    method = "ocr_fallback" if used_ocr else "pymupdf"
    return full_text, page_texts, page_count, method
