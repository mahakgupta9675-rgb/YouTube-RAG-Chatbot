# 🎥 YouTube Video Chatbot

A multimodal AI-powered YouTube Video Chatbot built using Python, Streamlit, and Google Gemini. It allows users to interact with YouTube video content through natural language questions and receive AI-generated answers.

## 🚀 Live Demo

**Try the application:**  
https://youtube-rag-chatbot-vnnaawdhoduhfabcofnjfd.streamlit.app/

## 📌 Project Overview

Understanding long YouTube videos can be time-consuming. This project provides an AI-powered solution that allows users to ask questions directly about video content.

Instead of manually watching an entire video or uploading a transcript, users simply provide a YouTube URL and interact with the video using natural language.

The application uses Google's Gemini multimodal capabilities to understand video content and generate relevant responses.

## 🎯 Key Features

- YouTube URL-based video input.
- AI-powered video understanding.
- Natural language question answering.
- Interactive chatbot interface.
- Conversation history.
- Follow-up question support.
- English, Hindi, and Hinglish question support.
- Cloud deployment using Streamlit Community Cloud.

## 🏗️ System Architecture

The application follows a multimodal AI architecture.

1. **User Input:** User provides a public YouTube video URL.
2. **URL Validation:** The application validates the YouTube URL.
3. **Gemini API:** The video URL and user question are sent to Google's Gemini API.
4. **Video Understanding:** Gemini processes the supported video input.
5. **Response Generation:** Gemini generates an answer based on the video content.
6. **Chat Interface:** Streamlit displays the response and maintains conversation history.

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| Streamlit | Web application interface |
| Google Gemini API | Multimodal AI and question answering |
| Google Gen AI SDK | Gemini API integration |
| python-dotenv | Environment variable management |
| Git & GitHub | Version control and source code management |
| Streamlit Community Cloud | Application deployment |

## ⚙️ Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/mahakgupta9675-rgb/YouTube-RAG-Chatbot.git
```

### 2. Navigate to the project directory

```bash
cd YouTube-RAG-Chatbot
```

### 3. Create a virtual environment

```bash
python -m venv .venv
```

Activate it on Windows:

```bash
.venv\Scripts\activate
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure your Gemini API key

Create a `.env` file in the project root:

```env
GOOGLE_API_KEY=your_gemini_api_key
```

Get your API key from Google AI Studio:

https://aistudio.google.com/apikey

Never commit your API key to GitHub.

### 6. Run the application

```bash
python -m streamlit run app.py
```

The application will open in your browser.

## 💬 How to Use

1. Open the application.
2. Paste a public YouTube video URL.
3. Click **Process Video**.
4. Wait for the video to be accepted for processing.
5. Enter your question in the chat interface.
6. Receive an AI-generated answer.
7. Ask follow-up questions about the video.

## 🔐 Security

- API keys are stored using environment variables.
- Local `.env` files should be excluded from version control.
- Streamlit Cloud secrets are used for deployed API credentials.

## 🚀 Future Improvements

- Video summarization.
- Timestamp-based answers.
- Better conversation memory.
- Support for more video formats and sources.
- Improved error handling.
- Video processing and API usage optimization.
- More advanced multimodal question answering.

## 👩‍💻 Author

**Mahak Gupta**

GitHub: https://github.com/mahakgupta9675-rgb

---

⭐ If you find this project interesting, consider giving the repository a star!
