
from src.embeddings import search_similar_chunks

query = "What is machine learning?"

print("\nSearching for:", query)

results = search_similar_chunks(query, n_results=3)

print("\nTOP 3 RELEVANT RESULTS\n")

for i, (document, metadata, distance) in enumerate(
    zip(
        results["documents"][0],
        results["metadatas"][0],
        results["distances"][0]
    ),
    start=1
):

    print(f"\nResult {i}")
    print("Source:", metadata["source"])
    print("Page:", metadata["page_number"])
    print("Distance:", round(distance, 4))
    print("Content:", document)

    print("-" * 50)
