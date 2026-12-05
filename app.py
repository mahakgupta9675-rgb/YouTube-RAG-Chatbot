
import streamlit as st
import os

from dotenv import load_dotenv

from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_google_genai import ChatGoogleGenerativeAI

from langchain_core.prompts import PromptTemplate
from langchain_core.runnables import (
    RunnableParallel,
    RunnablePassthrough,
    RunnableLambda
)
from langchain_core.output_parsers import StrOutputParser


# ==========================================
# 1. STREAMLIT CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="YouTube RAG Chatbot",
    page_icon="🎥",
    layout="centered"
)


# ==========================================
# 2. API KEY CONFIGURATION
# ==========================================

load_dotenv()

api_key = os.getenv("GOOGLE_API_KEY")

if not api_key:
    try:
        api_key = st.secrets["GOOGLE_API_KEY"]
    except Exception:
        api_key = None

if not api_key:
    st.error("Gemini API key not found. Configure Streamlit Secrets.")
    st.stop()


# ==========================================
# 3. INITIALIZE MODELS
# ==========================================

@st.cache_resource
def load_embedding_model():

    return HuggingFaceEmbeddings(
        model_name="sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2",
        model_kwargs={"device": "cpu"},
        encode_kwargs={"normalize_embeddings": True}
    )


@st.cache_resource
def load_llm():

    return ChatGoogleGenerativeAI(
        model="gemini-2.5-flash",
        temperature=0,
        google_api_key=api_key
    )


embedding_model = load_embedding_model()
llm = load_llm()


# ==========================================
# 4. CREATE FAISS VECTOR DATABASE
# ==========================================

def create_vector_store(transcript):

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=50
    )

    chunks = splitter.split_text(transcript)

    if not chunks:
        raise ValueError("No text chunks were created.")

    vector_store = FAISS.from_texts(
        texts=chunks,
        embedding=embedding_model
    )

    return vector_store


# ==========================================
# 5. CREATE RAG CHAIN
# ==========================================

def get_rag_chain(vector_store):

    retriever = vector_store.as_retriever(
        search_kwargs={"k": 5}
    )

    prompt = PromptTemplate(
        template="""
        You are a helpful YouTube video assistant.

        Answer using ONLY the provided context.

        Instructions:
        1. Do not use outside knowledge.
        2. Do not invent information.
        3. If the answer is unavailable, say:
           "I cannot find the answer in the video."
        4. Give clear and simple answers.
        5. Answer in the same language as the user's question.
        6. Support Hindi, English and Hinglish.

        Context:
        {context}

        Question:
        {question}

        Answer:
        """,
        input_variables=["context", "question"]
    )

    def format_docs(docs):

        return "\n\n".join(
            doc.page_content for doc in docs
        )

    parallel_chain = RunnableParallel({
        "context": retriever | RunnableLambda(format_docs),
        "question": RunnablePassthrough()
    })

    rag_chain = (
        parallel_chain
        | prompt
        | llm
        | StrOutputParser()
    )

    return rag_chain


# ==========================================
# 6. STREAMLIT USER INTERFACE
# ==========================================

st.title("🎥 YouTube RAG Chatbot")

st.write(
    "Upload a YouTube video transcript and ask "
    "questions about its content using AI."
)

st.divider()


# ==========================================
# 7. TRANSCRIPT UPLOAD
# ==========================================

st.subheader("📄 Upload Video Transcript")

uploaded_file = st.file_uploader(
    "Choose a transcript text file",
    type=["txt"]
)

if st.button("Process Transcript", type="primary"):

    # Clear previous video data
    st.session_state.pop("rag_chain", None)
    st.session_state.messages = []
    st.session_state.video_processed = False

    if uploaded_file is None:

        st.warning("Please upload a transcript file.")

    else:

        try:

            with st.spinner("Processing transcript..."):

                transcript = uploaded_file.getvalue().decode("utf-8")

                if not transcript.strip():
                    raise ValueError("The transcript file is empty.")

                vector_store = create_vector_store(transcript)

                rag_chain = get_rag_chain(vector_store)

                st.session_state.rag_chain = rag_chain
                st.session_state.video_processed = True
                st.session_state.file_name = uploaded_file.name

            st.success("Transcript processed successfully!")

        except Exception as e:

            st.error(f"Error processing transcript: {e}")


# ==========================================
# 8. CHAT INTERFACE
# ==========================================

if st.session_state.get("video_processed", False):

    st.success(
        f"Ready to chat with: {st.session_state.file_name}"
    )

if "rag_chain" in st.session_state:

    st.divider()

    st.subheader("💬 Chat with your video")

    if st.button("Clear Chat"):

        st.session_state.messages = []
        st.rerun()

    if "messages" not in st.session_state:
        st.session_state.messages = []

    # Display previous messages
    for message in st.session_state.messages:

        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    # User question
    question = st.chat_input(
        "Ask something about this video..."
    )

    if question:

        st.session_state.messages.append({
            "role": "user",
            "content": question
        })

        with st.chat_message("user"):
            st.markdown(question)

        with st.chat_message("assistant"):

            with st.spinner("Thinking..."):

                try:

                    answer = st.session_state.rag_chain.invoke(
                        question
                    )

                    st.markdown(answer)

                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": answer
                    })

                except Exception as e:

                    st.error(f"Error generating answer: {e}")
