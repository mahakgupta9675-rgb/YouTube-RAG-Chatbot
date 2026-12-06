
import os
import re
from urllib.parse import urlparse, parse_qs

import streamlit as st
from dotenv import load_dotenv
from google import genai


# ==========================================
# 1. STREAMLIT CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="YouTube Video Chatbot",
    page_icon="🎥",
    layout="centered"
)

st.title("🎥 YouTube Video Chatbot")

st.write(
    "Enter a public YouTube video URL and ask questions about its content."
)


# ==========================================
# 2. LOAD GEMINI API KEY
# ==========================================

load_dotenv()

api_key = os.getenv("GOOGLE_API_KEY")

if not api_key:
    try:
        api_key = st.secrets["GOOGLE_API_KEY"]
    except (KeyError, FileNotFoundError):
        api_key = None

if not api_key:
    st.error("Gemini API key is missing. Configure GOOGLE_API_KEY.")
    st.stop()

client = genai.Client(api_key=api_key)

MODEL_NAME = "gemini-3.5-flash-lite"


# ==========================================
# 3. VALIDATE YOUTUBE URL
# ==========================================

def validate_youtube_url(url):

    try:
        parsed_url = urlparse(url.strip())
        hostname = parsed_url.hostname or ""

        if hostname in ["youtu.be", "www.youtu.be"]:
            video_id = parsed_url.path.strip("/")

        elif hostname in [
            "youtube.com",
            "www.youtube.com",
            "m.youtube.com"
        ]:

            if parsed_url.path == "/watch":
                video_id = parse_qs(
                    parsed_url.query
                ).get("v", [""])[0]

            elif parsed_url.path.startswith(
                ("/embed/", "/shorts/", "/live/")
            ):
                parts = parsed_url.path.strip("/").split("/")
                video_id = parts[1] if len(parts) > 1 else ""

            else:
                return False

        else:
            return False

        return bool(re.fullmatch(r"[A-Za-z0-9_-]{11}", video_id))

    except Exception:
        return False


# ==========================================
# 4. ASK GEMINI ABOUT THE VIDEO
# ==========================================

def ask_video_question(video_url, question, chat_history):

    history_text = ""

    for message in chat_history[-8:]:
        role = "User" if message["role"] == "user" else "Assistant"
        history_text += f"\n{role}: {message['content']}"

    prompt = f"""
You are a helpful YouTube video assistant.

Analyze the provided video and answer the user's question
based on its actual audio and visual content.

Instructions:
1. Answer accurately based on the video.
2. Do not invent details.
3. If the information is not available, say so.
4. Answer in the same language as the user's question.
5. Support follow-up questions using the conversation history.

Previous conversation:
{history_text}

Current question:
{question}
"""

    response = client.interactions.create(
        model=MODEL_NAME,
        input=[
            {
                "type": "video",
                "uri": video_url
            },
            {
                "type": "text",
                "text": prompt
            }
        ]
    )

    answer = response.output_text

    if not answer:
        raise ValueError("Gemini returned an empty response.")

    return answer


# ==========================================
# 5. YOUTUBE URL INPUT
# ==========================================

video_url = st.text_input(
    "Enter YouTube Video URL",
    placeholder="https://www.youtube.com/watch?v=..."
)

if st.button("Process Video", type="primary"):

    if not video_url.strip():
        st.warning("Please enter a YouTube URL.")

    elif not validate_youtube_url(video_url):
        st.error("Please enter a valid YouTube video URL.")

    else:
        st.session_state.video_url = video_url.strip()
        st.session_state.messages = []
        st.session_state.video_processed = True

        st.success("YouTube URL accepted! You can now ask questions.")


# ==========================================
# 6. CHAT INTERFACE
# ==========================================

if st.session_state.get("video_processed", False):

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

        previous_messages = st.session_state.messages.copy()

        st.session_state.messages.append({
            "role": "user",
            "content": question
        })

        with st.chat_message("user"):
            st.markdown(question)

        with st.chat_message("assistant"):

            with st.spinner("Gemini is analyzing the video..."):

                try:
                    answer = ask_video_question(
                        st.session_state.video_url,
                        question,
                        previous_messages
                    )

                    st.markdown(answer)

                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": answer
                    })

                except Exception as e:

                    st.error(f"Error: {str(e)}")

                    # Remove unanswered user message
                    st.session_state.messages.pop()
