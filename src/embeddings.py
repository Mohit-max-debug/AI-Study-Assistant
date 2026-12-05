
import chromadb
from sentence_transformers import SentenceTransformer


# Load embedding model
def load_embedding_model():

    print("Loading embedding model...")

    model = SentenceTransformer("all-MiniLM-L6-v2")

    print("Embedding model loaded successfully!")

    return model


# Create ChromaDB collection
def create_vector_store():

    client = chromadb.PersistentClient(
        path="./vectorstore"
    )

    collection = client.get_or_create_collection(
        name="study_materials",
        metadata={"hnsw:space": "cosine"}
    )

    return collection


# Convert chunks into embeddings and store them
def store_chunks(chunks):

    if not chunks:
        raise ValueError("No chunks available to store.")

    model = load_embedding_model()

    collection = create_vector_store()

    texts = [chunk["text"] for chunk in chunks]

    embeddings = model.encode(
        texts,
        show_progress_bar=True,
        convert_to_numpy=True
    )

    ids = [
        f"{chunk['source']}__{i}"
        for i, chunk in enumerate(chunks)
    ]

    metadatas = [
        {
            "source": chunk["source"],
            "page_number": chunk["page_number"],
            "chunk_index": i
        }
        for i, chunk in enumerate(chunks)
    ]

    # Store in batches
    batch_size = 64

    for start in range(0, len(chunks), batch_size):

        end = start + batch_size

        collection.upsert(
            ids=ids[start:end],
            embeddings=embeddings[start:end].tolist(),
            documents=texts[start:end],
            metadatas=metadatas[start:end]
        )

    print("\nEmbeddings stored successfully!")

    print("Total stored chunks:", collection.count())

    return collection


# Search relevant chunks

def search_similar_chunks(query, n_results=3, selected_document=None):

    model = load_embedding_model()
    collection = create_vector_store()

    query_embedding = model.encode(query).tolist()

    search_parameters = {
        "query_embeddings": [query_embedding],
        "n_results": n_results
    }

    # Search only within the selected PDF
    if selected_document and selected_document != "All documents":
        search_parameters["where"] = {
            "source": selected_document
        }

    results = collection.query(**search_parameters)

    return results
