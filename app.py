
import streamlit as st
import os
import re

from urllib.parse import urlparse, parse_qs
from dotenv import load_dotenv

from youtube_transcript_api import YouTubeTranscriptApi

from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS

from langchain_google_genai import ChatGoogleGenerativeAI

from langchain_core.prompts import PromptTemplate
from langchain_core.runnables import (RunnableParallel, RunnablePassthrough, RunnableLambda)
from langchain_core.output_parsers import StrOutputParser


# ==========================================
# 1. LOAD API KEY AND INITIALIZE MODELS
# ==========================================

load_dotenv()

if not os.getenv("GOOGLE_API_KEY"):
    st.error("Gemini API key not found. Check your .env file.")
    st.stop()

embedding_model = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2",
    model_kwargs={"device": "cpu"},
    encode_kwargs={"normalize_embeddings": True}
)

llm = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash-lite",
    temperature=0
)


# ==========================================
# 2. EXTRACT YOUTUBE TRANSCRIPT
# ==========================================

def get_transcript(video_id):

    youtube_api = YouTubeTranscriptApi()

    fetched_transcript = youtube_api.fetch(
        video_id,
        languages=["en","hi"]
    )

    transcript = " ".join(
        snippet.text for snippet in fetched_transcript
    )

    return transcript


# ==========================================
# 3. CREATE FAISS VECTOR DATABASE
# ==========================================

def create_vector_store(transcript):

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=50
    )

    chunks = splitter.split_text(transcript)

    vector_store = FAISS.from_texts(
        texts=chunks,
        embedding=embedding_model
    )

    return vector_store


# ==========================================
# 4. CREATE RAG CHAIN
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
        1. Answer using ONLY the provided context.
        2. Do not use outside knowledge.
        3. Do not invent information.
        4. If the answer is not available in the context,
        say that you cannot find the answer in the video.
        5. Always answer in the SAME LANGUAGE as the user's question.
        6. If the question is in English, answer in English.
        7. If the question is in Hindi, answer in Hindi.
        8. If the question is in Hinglish, answer in Hinglish.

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
# 5. STREAMLIT INTERFACE
# ==========================================

st.set_page_config(
    page_title="YouTube RAG Chatbot",
    page_icon="🎥",
    layout="centered"
)

st.title("🎥 YouTube RAG Chatbot")

st.write(
    """Enter a YouTube video URL and ask questions about its content.
    process its transcript,and get answers using AI."""
)


# YouTube URL input

video_url = st.text_input(
    "Enter YouTube Video URL"
)


# Process Video button

if st.button("Process Video"):

    st.session_state.messages = []
    st.session_state.pop("rag_chain", None)
    st.session_state.pop("video_id", None)
    st.session_state.video_processed = False

    if video_url:

        try:

            parsed_url = urlparse(video_url)

            if parsed_url.hostname in [
                "youtu.be", "www.youtu.be"
            ]:

                video_id = parsed_url.path.strip("/")

            elif parsed_url.hostname in [
                "youtube.com",
                "www.youtube.com",
                "m.youtube.com"
            ]:

                if parsed_url.path == "/watch":

                    video_id = parse_qs(
                        parsed_url.query
                    ).get("v", [""])[0]

                elif parsed_url.path.startswith(
                    ("/embed/", "/shorts/")
                ):

                    video_id = parsed_url.path.split("/")[2]

                else:

                    video_id = ""

            else:

                video_id = ""

            if not re.fullmatch(
                r"[A-Za-z0-9_-]{11}", video_id
            ):

                st.error("Please enter a valid YouTube video URL.")
                st.stop()

            with st.spinner("Processing video..."):

                transcript = get_transcript(video_id)

                if not transcript.strip():

                    st.error("No transcript found for this video.")
                    st.stop()

                vector_store = create_vector_store(transcript)

                st.session_state.rag_chain = get_rag_chain(
                    vector_store
                )

                st.session_state.video_id = video_id
                st.session_state.video_processed = True

            st.success("Video processed successfully!")

        except Exception as e:

            st.error(f"Error processing video: {e}")

    else:

        st.warning("Please enter a YouTube URL.")


# ==========================================
# 6. CHAT INTERFACE
# ==========================================

if st.session_state.get("video_processed", False):
    st.success("Your video is ready. Ask your questions!")

if "rag_chain" in st.session_state:
    st.subheader("💬 Chat with your video")

    if st.button("Clear Chat"):
        st.session_state.messages = []
        st.rerun()
    

    for message in st.session_state.get("messages", []):

        with st.chat_message(message["role"]):

            st.markdown(message["content"])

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

                answer = st.session_state.rag_chain.invoke(
                    question
                )

                st.markdown(answer)

        st.session_state.messages.append({
            "role": "assistant",
            "content": answer
        })
