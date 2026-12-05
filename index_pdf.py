
### Now we need to connect our PDF processor with the embedding system

from src.pdf_processor import process_pdf
from src.embeddings import store_chunks


# PDF location
pdf_path = "data/raw/Introduction to Machine Learning with Python ( PDFDrive.com )-min.pdf"


print("\nStarting AI Study Assistant indexing...")

# Step 1: Process PDF
chunks = process_pdf(pdf_path)

print("\nPDF processing completed!")
print("Total chunks:", len(chunks))


# Step 2: Generate embeddings and store in ChromaDB
collection = store_chunks(chunks)


print("\nINDEXING COMPLETED SUCCESSFULLY!")

print("Total vectors in database:", collection.count())
