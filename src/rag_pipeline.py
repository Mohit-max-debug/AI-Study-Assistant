import os
import chromadb
from pathlib import Path
from groq import Groq
from dotenv import dotenv_values
from sentence_transformers import SentenceTransformer

# Get the project root
PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Read .env directly
ENV_PATH = PROJECT_ROOT / ".env"
env_config = dotenv_values(ENV_PATH)

# Load the key into the environment
api_key = env_config.get("GROQ_API_KEY")

if api_key:
    os.environ["GROQ_API_KEY"] = api_key

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GROQ_MODEL = env_config.get("GROQ_MODEL", "openai/gpt-oss-20b")

print("Environment file exists:", ENV_PATH.exists())
print("Groq API key loaded:", bool(GROQ_API_KEY))

if not GROQ_API_KEY:
    raise ValueError("GROQ_API_KEY is missing. Check your .env file.")

groq_client = Groq(api_key=GROQ_API_KEY)

# Load embedding model once per application process
print("Loading embedding model...")

embedding_model = SentenceTransformer("all-MiniLM-L6-v2")

print("Embedding model loaded!")


# Initialize Groq client
if not GROQ_API_KEY:
    raise ValueError("GROQ_API_KEY is missing. Check your .env file.")

groq_client = Groq(api_key=GROQ_API_KEY)


# Connect to existing ChromaDB
chroma_client = chromadb.PersistentClient(
    path="./vectorstore"
)

collection = chroma_client.get_collection(
    name="study_materials"
)


# Step 1: Retrieve relevant document chunks
def retrieve_chunks(question, n_results=4):

    query_embedding = embedding_model.encode(
        question,
        convert_to_numpy=True
    ).tolist()

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=min(n_results, collection.count())
    )

    retrieved_chunks = []

    for document, metadata, distance in zip(
        results["documents"][0],
        results["metadatas"][0],
        results["distances"][0]
    ):

        retrieved_chunks.append({
            "text": document,
            "source": metadata["source"],
            "page": metadata["page_number"],
            "distance": distance
        })

    return retrieved_chunks


# Step 2: Generate answer using Groq
def generate_answer(question, retrieved_chunks):

    context = ""

    for i, chunk in enumerate(retrieved_chunks, start=1):

        context += (
            f"\n[Chunk {i} | Source: {chunk['source']} "
            f"| Page: {chunk['page']}]\n"
            f"{chunk['text']}\n"
        )

    system_prompt = """
    You are an intelligent AI Study Assistant.

    Answer student questions using only the supplied
    study material.

    Instructions:
    1. Explain concepts in simple language.
    2. Give examples whenever useful.
    3. Do not invent information.
    4. If the answer is not available in the context,
       clearly say that it was not found in the uploaded material.
    5. Mention the source PDF and page number when relevant.
    """

    user_prompt = f"""
    Study Material:

    {context}

    Student Question:

    {question}

    Provide a clear and educational answer.
    """

    response = groq_client.chat.completions.create(
        model=GROQ_MODEL,
        messages=[
            {
                "role": "system",
                "content": system_prompt
            },
            {
                "role": "user",
                "content": user_prompt
            }
        ],
        temperature=0.3,
        max_tokens=800
    )

    return response.choices[0].message.content


# Step 3: Complete RAG pipeline
def answer_question(question):

    if not question.strip():
        raise ValueError("Please enter a question.")

    if collection.count() == 0:
        raise ValueError("No documents found in the vector database.")

    print("\nRetrieving relevant information...")

    retrieved_chunks = retrieve_chunks(question)

    print("Relevant chunks retrieved!")

    print("Generating AI response...")

    answer = generate_answer(question, retrieved_chunks)

    sources = []

    for chunk in retrieved_chunks:

        source_info = {
            "source": chunk["source"],
            "page": chunk["page"]
        }

        if source_info not in sources:
            sources.append(source_info)

    return {
        "answer": answer,
        "sources": sources
    }
