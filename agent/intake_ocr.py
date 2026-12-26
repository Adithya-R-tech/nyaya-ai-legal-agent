import os
from io import BytesIO
import fitz  # PyMuPDF
from PIL import Image
from docx import Document
from google import genai
from dotenv import load_dotenv

load_dotenv()


def _get_gemini_client():
    """Returns an initialized Gemini API client using GEMINI_API_KEY."""
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise ValueError("GEMINI_API_KEY not found in .env file.")
    return genai.Client(api_key=api_key)


def _extract_images_from_pdf(pdf_bytes: bytes, max_pages: int = 10) -> list[Image.Image]:
    """Converts PDF pages into PIL Images for high-accuracy Tamil/English OCR."""
    images = []
    doc = fitz.open(stream=pdf_bytes, filetype="pdf")
    total_pages = min(len(doc), max_pages)

    for page_num in range(total_pages):
        page = doc[page_num]
        # 2x zoom gives crisp text for scanned/handwritten Tamil documents
        pix = page.get_pixmap(matrix=fitz.Matrix(2, 2))
        img = Image.open(BytesIO(pix.tobytes("png")))
        images.append(img)

    doc.close()
    return images


def _extract_text_from_docx(docx_bytes: bytes) -> str:
    """Extracts paragraphs and tables from a Word (.docx) document."""
    doc = Document(BytesIO(docx_bytes))
    parts = []

    for para in doc.paragraphs:
        text = para.text.strip()
        if text:
            parts.append(text)

    for table in doc.tables:
        for row in table.rows:
            row_text = " | ".join(cell.text.strip() for cell in row.cells if cell.text.strip())
            if row_text:
                parts.append(row_text)

    return "\n".join(parts)


def extract_and_translate_document(uploaded_files, doc_language: str = "Auto-Detect (Tamil + English)") -> str:
    """
    Reads uploaded PDFs, images, or Word (.docx) files (Tamil handwritten, scanned FIR,
    Patta/Chitta, or English docs), extracts text via Gemini Vision / python-docx,
    and produces a structured Legal English translation.
    """
    client = _get_gemini_client()
    all_page_contents = []

    for file_idx, uploaded_file in enumerate(uploaded_files, start=1):
        file_name = uploaded_file.name
        file_bytes = uploaded_file.getvalue()
        ext = os.path.splitext(file_name)[1].lower()

        if ext == ".docx":
            raw_text = _extract_text_from_docx(file_bytes)
            if not raw_text.strip():
                all_page_contents.append(
                    f"### Document {file_idx}: `{file_name}`\n\n[No readable text found in Word document.]\n"
                )
                continue

            prompt = f"""
You are an expert Legal Translator and Document Clerk specializing in Indian Law and Tamil Nadu judicial/revenue documents (FIRs, Charge Sheets, Witness Statements, Patta/Chitta, Sale Deeds, Legal Notices).

Document Name: {file_name} (Word Document)
Expected Language Mode: {doc_language}

Raw Document Text:
---
{raw_text}
---

Instructions:
1. Read ALL text carefully (names, survey numbers, dates, amounts, statements).
2. Translate any Tamil text into accurate, formal **Legal English**. Keep exact proper nouns, survey numbers (S.F. No.), Patta numbers, door numbers, dates, and statutory sections verbatim.
3. Do NOT guess or fabricate facts.
4. Structure the output cleanly with:
   - **Document Header / Type** (e.g., FIR, Patta, Witness Statement, Agreement)
   - **Translated Legal Content**
   - **Key Entities Extracted** (Names, Dates, Locations, Amounts, Survey/Case Numbers)
"""
            response = client.models.generate_content(
                model="gemini-3.5-flash-lite",
                contents=prompt,
            )
            all_page_contents.append(
                f"### Document {file_idx}: `{file_name}` — Word Document\n\n{response.text}\n"
            )
            continue

        if ext == ".pdf":
            page_images = _extract_images_from_pdf(file_bytes, max_pages=10)
        elif ext in (".png", ".jpg", ".jpeg"):
            page_images = [Image.open(BytesIO(file_bytes))]
        else:
            continue

        for page_idx, img in enumerate(page_images, start=1):
            prompt = f"""
You are an expert Legal Translator and Document Clerk specializing in Indian Law and Tamil Nadu judicial/revenue documents (FIRs, Charge Sheets, Witness Statements, Patta/Chitta, Sale Deeds, Legal Notices).

Document Name: {file_name} (Page {page_idx})
Expected Language Mode: {doc_language}

Instructions:
1. Read ALL text on this page carefully (including handwritten Tamil, stamped seals, printed tables, survey numbers, dates, amounts, and names).
2. Translate any Tamil text into accurate, formal **Legal English**. Keep exact proper nouns, survey numbers (S.F. No.), Patta numbers, door numbers, dates, and statutory sections verbatim.
3. If a word or number is unclear/illegible, mark it explicitly as `[Illegible]` — do NOT guess or fabricate facts.
4. Structure the output cleanly with:
   - **Document Header / Type** (e.g., FIR, Patta, Witness Statement, Agreement)
   - **Translated Legal Content**
   - **Key Entities Extracted** (Names, Dates, Locations, Amounts, Survey/Case Numbers)
"""
            response = client.models.generate_content(
                model="gemini-3.5-flash-lite",
                contents=[img, prompt],
            )
            all_page_contents.append(
                f"### Document {file_idx}: `{file_name}` — Page {page_idx}\n\n{response.text}\n"
            )

    if not all_page_contents:
        return "No readable PDF, Word (.docx), or image pages were found."

    return "\n---\n\n".join(all_page_contents)