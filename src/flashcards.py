
from src.rag_pipeline import groq_client, GROQ_MODEL


def generate_flashcards(text, number=10):

    if not text.strip():
        return "No study material available."

    # Limit input size to avoid Groq token limits
    words = text.split()
    text = " ".join(words[:1200])

    prompt = f"""
    You are an expert educational assistant.

    Generate exactly {number} flashcards from the
    following study material.

    Rules:
    1. Focus on important concepts.
    2. Questions should test understanding.
    3. Answers should be short and clear.
    4. Do not invent information.
    5. Use this format:

    Card 1:
    Question: ...
    Answer: ...

    Card 2:
    Question: ...
    Answer: ...

    Study material:
    {text}
    """

    response = groq_client.chat.completions.create(
        model=GROQ_MODEL,
        messages=[
            {
                "role": "system",
                "content": "You create educational flashcards."
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.3,
        max_tokens=1200
    )

    return response.choices[0].message.content
