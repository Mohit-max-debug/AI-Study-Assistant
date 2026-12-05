
import streamlit as st

# Page configuration
st.set_page_config(
    page_title="AI Study Assistant",
    page_icon="📚",
    layout="wide"
)

# Application title
st.title("📚 AI Study Assistant")

st.write(
    "Your personal AI learning platform. "
    "Upload study materials and learn with AI."
)

# Sidebar
st.sidebar.title("Navigation")

menu = st.sidebar.selectbox(
    "Choose a feature",
    [
        "Home",
        "Chat with PDF",
        "Summarization",
        "Flashcards",
        "MCQ Quiz"
    ]
)

# Home page
if menu == "Home":

    st.header("Welcome to AI Study Assistant")

    st.write(
        "This application helps students understand "
        "their study materials using Generative AI and RAG."
    )

    st.subheader("Available Features")

    col1, col2 = st.columns(2)

    with col1:
        st.info("📄 Upload and process PDF documents")
        st.info("💬 Ask questions using RAG")

    with col2:
        st.info("📝 Generate document summaries")
        st.info("🎯 Generate flashcards and quizzes")

# Other pages (we will implement these step by step)


elif menu == "Chat with PDF":

    import os
    import hashlib
    from src.pdf_processor import process_pdf
    from src.embeddings import store_chunks

    st.header("📄 Chat with your PDF")
    
    st.divider()

    st.subheader("💬 Ask Questions About Your PDF")

    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []

    # Display previous messages
    for message in st.session_state.chat_history:

        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    # User question
    question = st.chat_input(
        "Ask something about your uploaded PDF..."
    )

    if question:

        # Display user message
        st.session_state.chat_history.append({
            "role": "user",
            "content": question
        })

        with st.chat_message("user"):
            st.markdown(question)

        # Generate AI answer
        with st.chat_message("assistant"):

            with st.spinner("Searching your PDF and generating answer..."):

                try:
                    from src.rag_pipeline import answer_question

                    result = answer_question(question)

                    answer = result["answer"]

                    st.markdown(answer)

                    # Display source references
                    with st.expander("📚 View Sources"):
                        for source in result["sources"]:
                            st.write(
                                f"PDF: {source['source']}"
                            )
                            st.write(
                                f"Page: {source['page']}"
                            )

                    st.session_state.chat_history.append({
                        "role": "assistant",
                        "content": answer
                    })

                except Exception as e:
                    st.error(f"Error: {e}")


    st.write("Upload your study material and process it for AI-powered learning.")

    uploaded_file = st.file_uploader(
        "Upload your PDF document",
        type=["pdf"]
    )

    if uploaded_file is not None:

        st.success(f"Uploaded: {uploaded_file.name}")

        if st.button("Process PDF"):

            os.makedirs("data/raw", exist_ok=True)

            save_path = os.path.join(
                "data", "raw", uploaded_file.name
            )

            try:
                with st.spinner("Processing your PDF..."):

                    with open(save_path, "wb") as f:
                        f.write(uploaded_file.getbuffer())

                    chunks = process_pdf(save_path)

                    if not chunks:
                        st.warning("No readable text found in this PDF.")

                    else:
                        # Give this document a unique source ID
                        document_id = hashlib.sha256(
                            uploaded_file.getvalue()
                        ).hexdigest()[:12]

                        for i, chunk in enumerate(chunks):
                            chunk["source"] = (
                                f"{uploaded_file.name}_{document_id}"
                            )
                            chunk["chunk_index"] = i

                        store_chunks(chunks)

                        st.success("PDF processed and indexed successfully!")

                        st.write("Total chunks:", len(chunks))

                        st.write("Document:", uploaded_file.name)

                        st.session_state["pdf_processed"] = True

            except Exception as e:
                st.error(f"Error processing PDF: {e}")



##### if you upload the document and process it, you can now ask questions about it in the chat above.
#### by using llm you will get the summary

elif menu == "Summarization":

    from src.pdf_processor import process_pdf
    from src.summarizer import generate_summary

    st.header("📝 PDF Summarization")

    st.write(
        "Upload your PDF and generate an AI-powered summary."
    )

    uploaded_file = st.file_uploader(
        "Upload PDF for summarization",
        type=["pdf"],
        key="summary_pdf"
    )

    if uploaded_file is not None:

        if st.button("Generate Summary"):

            with st.spinner("Generating summary..."):

                try:
                    import os

                    os.makedirs("data/raw", exist_ok=True)

                    save_path = os.path.join(
                        "data/raw",
                        uploaded_file.name
                    )

                    with open(save_path, "wb") as f:
                        f.write(uploaded_file.getbuffer())

                    chunks = process_pdf(save_path)

                    if not chunks:
                        st.warning("No readable text found.")
                    else:
                        # Limit input size for the first version
                        text = "\n\n".join(
                            chunk["text"] for chunk in chunks
                        )

                        summary = generate_summary(text)

                        st.subheader("Your PDF Summary")
                        st.markdown(summary)

                except Exception as e:
                    st.error(f"Error: {e}")



elif menu == "Flashcards":

    import os
    from src.pdf_processor import process_pdf
    from src.flashcards import generate_flashcards

    st.header("🎴 AI Flashcard Generator")

    st.write(
        "Generate question-and-answer flashcards "
        "from your study material."
    )

    uploaded_file = st.file_uploader(
        "Upload your study PDF",
        type=["pdf"],
        key="flashcard_pdf"
    )

    number = st.slider(
        "Number of flashcards",
        min_value=5,
        max_value=20,
        value=10
    )

    if uploaded_file is not None:

        if st.button("Generate Flashcards"):

            with st.spinner("Generating flashcards..."):

                try:
                    os.makedirs("data/raw", exist_ok=True)

                    save_path = os.path.join(
                        "data", "raw", uploaded_file.name
                    )

                    with open(save_path, "wb") as f:
                        f.write(uploaded_file.getbuffer())

                    chunks = process_pdf(save_path)

                    text = "\n\n".join(
                        chunk["text"] for chunk in chunks
                    )

                    if not text.strip():
                        st.warning("No readable text found.")
                    else:
                        result = generate_flashcards(
                            text,
                            number
                        )

                        st.session_state["flashcards"] = result

                except Exception as e:
                    st.error(f"Error: {e}")

    if "flashcards" in st.session_state:
        st.subheader("Your AI Flashcards")
        st.markdown(st.session_state["flashcards"])


elif menu == "MCQ Quiz":

    import os
    from src.pdf_processor import process_pdf
    from src.mcq_generator import generate_mcq

    st.header("📝 AI MCQ Quiz Generator")
    st.write("Generate practice questions from your study PDF.")

    uploaded_file = st.file_uploader(
        "Upload your study PDF",
        type=["pdf"],
        key="mcq_pdf"
    )

    number = st.slider(
        "Number of questions",
        min_value=5,
        max_value=20,
        value=10
    )

    if uploaded_file is not None:

        if st.button("Generate Quiz"):

            with st.spinner("Generating your quiz..."):

                try:
                    os.makedirs("data/raw", exist_ok=True)

                    save_path = os.path.join(
                        "data/raw",
                        uploaded_file.name
                    )

                    with open(save_path, "wb") as f:
                        f.write(uploaded_file.getbuffer())

                    chunks = process_pdf(save_path)

                    text = "\n\n".join(
                        chunk["text"] for chunk in chunks
                    )

                    if not text.strip():
                        st.warning("No readable text found in this PDF.")
                    else:
                        result = generate_mcq(text, number)
                        st.session_state["mcq_result"] = result

                except Exception as e:
                    st.error(f"Error: {e}")

    if "mcq_result" in st.session_state:
        st.subheader("Your Practice Quiz")
        st.markdown(st.session_state["mcq_result"])

