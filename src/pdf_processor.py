
import re
from pathlib import Path
from pypdf import PdfReader


def extract_pdf_text(pdf_path):
    """
    Extract text from every page of a PDF.
    """

    reader = PdfReader(pdf_path)

    pages = []

    for page_number, page in enumerate(reader.pages, start=1):

        text = page.extract_text() or ""

        pages.append({
            "page_number": page_number,
            "text": text
        })

    return pages


def clean_text(text):
    """
    Clean extracted PDF text.
    """

    # Replace multiple spaces with a single space
    text = re.sub(r"[ \t]+", " ", text)

    # Remove excessive blank lines
    text = re.sub(r"\n+", "\n", text)

    # Remove leading and trailing whitespace
    text = text.strip()

    return text


def chunk_text(text, chunk_size=800, overlap=150):
    """
    Divide text into smaller overlapping chunks.
    """

    if chunk_size <= 0:
        raise ValueError("chunk_size must be positive")

    if overlap < 0 or overlap >= chunk_size:
        raise ValueError("overlap must be between 0 and chunk_size")

    chunks = []

    start = 0

    while start < len(text):

        end = min(start + chunk_size, len(text))

        # Try to end at a word boundary
        if end < len(text):
            boundary = text.rfind(" ", start, end)

            if boundary > start:
                end = boundary

        chunk = text[start:end].strip()

        if chunk:
            chunks.append(chunk)

        if end >= len(text):
            break

        start = end - overlap

    return chunks


def process_pdf(pdf_path):
    """
    Complete PDF processing pipeline.
    """

    pdf_path = Path(pdf_path)

    if not pdf_path.exists():
        raise FileNotFoundError(f"PDF not found: {pdf_path}")

    if pdf_path.suffix.lower() != ".pdf":
        raise ValueError("Please provide a PDF file")

    pages = extract_pdf_text(pdf_path)

    all_chunks = []

    for page in pages:

        cleaned_text = clean_text(page["text"])

        if not cleaned_text:
            continue

        page_chunks = chunk_text(cleaned_text)

        for chunk in page_chunks:

            all_chunks.append({
                "text": chunk,
                "page_number": page["page_number"],
                "source": pdf_path.name
            })

    return all_chunks


if __name__ == "__main__":

    pdf_path ="data/raw/Introduction to Machine Learning with Python ( PDFDrive.com )-min.pdf"
    print("Starting PDF processing...")

    chunks = process_pdf(pdf_path)

    print("\nPDF PROCESSING COMPLETED")

    print("Total chunks:", len(chunks))

    if chunks:
        print("\nFirst chunk:")
        print(chunks[0]["text"])

        print("\nMetadata:")
        print("Source:", chunks[0]["source"])
        print("Page:", chunks[0]["page_number"])
    else:
        print("No readable text found in PDF.")
