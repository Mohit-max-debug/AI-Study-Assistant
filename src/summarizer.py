####
##### here we use map reducer beacuse the text can be very long and we want to summarize it in chunks and cobimne it 



from src.rag_pipeline import groq_client, GROQ_MODEL


def summarize_chunk(text):

    response = groq_client.chat.completions.create(
        model=GROQ_MODEL,
        messages=[
            {
                "role": "system",
                "content": "Summarize educational material clearly and accurately."
            },
            {
                "role": "user",
                "content": f"""
                Summarize this study material.
                Keep important definitions and concepts.
                Use simple language and bullet points.

                Material:
                {text}
                """
            }
        ],
        temperature=0.3,
        max_tokens=400
    )

    return response.choices[0].message.content


def generate_summary(text):

    if not text.strip():
        return "No text available for summarization."

    # Divide text into smaller chunks
    words = text.split()
    chunk_size = 1200

    chunks = [
        " ".join(words[i:i + chunk_size])
        for i in range(0, len(words), chunk_size)
    ]

    summaries = []

    # MAP: Summarize each chunk
    for index, chunk in enumerate(chunks):

        print(f"Summarizing chunk {index + 1}/{len(chunks)}")

        summary = summarize_chunk(chunk)
        summaries.append(summary)

    # REDUCE: Combine intermediate summaries
    combined_summary = "\n\n".join(summaries)

    # If intermediate summaries are still large,
    # summarize them in smaller groups.
    while len(combined_summary.split()) > 1200:

        words = combined_summary.split()

        groups = [
            " ".join(words[i:i + 1200])
            for i in range(0, len(words), 1200)
        ]

        summaries = [
            summarize_chunk(group)
            for group in groups
        ]

        combined_summary = "\n\n".join(summaries)

    # Final summary
    final_summary = summarize_chunk(
        "Create one complete, well-organized study summary "
        "from these intermediate summaries:\n\n"
        + combined_summary
    )

    return final_summary
