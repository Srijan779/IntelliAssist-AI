"""Text extraction for uploaded documents (PDF, DOCX, TXT)."""
import docx
from pypdf import PdfReader


def extract_text_from_file(file) -> str:
    extracted_text = ""
    file_name = file.name

    if file_name.endswith(".pdf"):
        pdf_reader = PdfReader(file)
        for i, page in enumerate(pdf_reader.pages):
            page_content = page.extract_text()
            if page_content:
                extracted_text += f"\n[Document: {file_name} | Page {i+1}]\n" + page_content

    elif file_name.endswith(".docx"):
        doc = docx.Document(file)
        extracted_text += f"\n[Document: {file_name}]\n"
        for paragraph in doc.paragraphs:
            if paragraph.text:
                extracted_text += paragraph.text + "\n"

    elif file_name.endswith(".txt"):
        extracted_text += f"\n[Document: {file_name}]\n"
        extracted_text += file.read().decode("utf-8", errors="ignore")

    return extracted_text
