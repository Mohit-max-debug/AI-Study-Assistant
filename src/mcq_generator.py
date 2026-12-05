
from src.rag_pipeline import groq_client, GROQ_MODEL


def generate_mcq(text, number=10):

    if not text.strip():
        return "No study material available."

    # Limit input to avoid Groq token limits
    words = text.split()
    text = " ".join(words[:1200])

    prompt = f"""
You are an expert exam question generator.

Generate exactly {number} multiple-choice questions
from the following study material.

Rules:
1. Each question must have four options: A, B, C, D.
2. Only one option should be correct.
3. Questions should test conceptual understanding.
4. Do not use information outside the study material.
5. Clearly mention the correct answer.
6. Give a short explanation for each answer.

Use this format:

Question 1: ...

A. ...
B. ...
C. ...
D. ...

Correct Answer: ...
Explanation: ...

Study Material:
{text}
"""

    response = groq_client.chat.completions.create(
        model=GROQ_MODEL,
        messages=[
            {
                "role": "system",
                "content": "You generate accurate educational MCQ quizzes."
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.3,
        max_tokens=1800
    )

    return response.choices[0].message.content
