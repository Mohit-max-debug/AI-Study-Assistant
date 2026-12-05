
from src.rag_pipeline import answer_question


print("\n===================================")
print("       AI STUDY ASSISTANT")
print("===================================")

print("\nAsk questions about your uploaded PDF.")
print("Type 'exit' to stop.\n")


while True:

    question = input("\nYou: ")

    if question.lower().strip() == "exit":
        print("\nThank you for using AI Study Assistant!")
        break

    try:

        result = answer_question(question)

        print("\nAI Assistant:")
        print(result["answer"])

        print("\nSources:")

        for source in result["sources"]:
            print(
                f"- {source['source']} "
                f"(Page {source['page']})"
            )

        print("\n" + "=" * 50)

    except Exception as e:

        print("\nError:", e)
