
from src.pdf_processor import process_pdf

# PDF file path
pdf_path = "data/raw/Introduction to Machine Learning with Python ( PDFDrive.com )-min.pdf"

# Process PDF
chunks = process_pdf(pdf_path)

# Display results
print("\nPDF PROCESSING COMPLETED")

print("Total chunks:", len(chunks))

print("\nFirst chunk:")
print(chunks[0]["text"])

print("\nChunk metadata:")
print("Source:", chunks[0]["source"])
print("Page number:", chunks[0]["page_number"])
