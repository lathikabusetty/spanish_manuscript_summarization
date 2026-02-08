import fitz  # PyMuPDF
from pdf2image import convert_from_path
import pytesseract
import os

# ✅ Set Tesseract path (update only if not in PATH)
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

# ✅ Extract text from all pages (OCR fallback if needed)
def extract_text_with_pages(pdf_path):
    doc = fitz.open(pdf_path)
    text_by_page = {}

    for page_num in range(len(doc)):
        page = doc.load_page(page_num)
        text = page.get_text()

        # ❗ Use OCR if no text extracted
        if not text.strip():
            text = ocr_page(pdf_path, page_num)

        if text.strip():
            text_by_page[f"Page {page_num + 1}"] = text.strip()

    return text_by_page

# ✅ Extract text from a specific page (OCR fallback if needed)
def extract_page(pdf_path, page_number):
    doc = fitz.open(pdf_path)
    if 0 <= page_number < len(doc):
        text = doc.load_page(page_number).get_text().strip()

        if not text:
            text = ocr_page(pdf_path, page_number)

        return text.strip()
    return ""

# ✅ OCR Fallback using pdf2image + pytesseract
def ocr_page(pdf_path, page_num):
    try:
        # No need to set poppler_path here because it's in PATH
        images = convert_from_path(
            pdf_path,
            first_page=page_num + 1,
            last_page=page_num + 1
        )
        if images:
            image = images[0]
            text = pytesseract.image_to_string(image, lang="eng+spa")
            print(f"🧠 OCR used on Page {page_num + 1}")
            return text
    except Exception as e:
        print(f"❌ OCR failed on Page {page_num + 1}: {str(e)}")
    return ""
