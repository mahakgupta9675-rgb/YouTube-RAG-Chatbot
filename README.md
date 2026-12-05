
# 🎥 YouTube RAG Chatbot

An AI-powered YouTube chatbot that allows users to interact with video content by asking questions and receiving context-aware answers using Retrieval-Augmented Generation (RAG).

## 📌 Problem Statement

Watching long YouTube videos to find specific information can be time-consuming. Users often need to search through entire videos to understand particular concepts or retrieve important details.

This project addresses that problem by building an AI-powered chatbot that extracts YouTube video transcripts, processes the content, and answers user questions based on the video's information.

## 🎯 Project Objectives

- Extract transcripts from YouTube videos.
- Convert video transcripts into manageable text chunks.
- Generate semantic embeddings using Hugging Face.
- Store embeddings in a FAISS vector database.
- Retrieve relevant information based on user questions.
- Generate context-aware answers using Google's Gemini LLM.
- Support Hindi and English transcript retrieval and multilingual questions.
- Provide a simple interactive web interface using Streamlit.

## 🏗️ System Architecture

```text
             YouTube Video URL
                    |
                    v
          YouTube Transcript API
                    |
                    v
             Transcript Text
                    |
                    v
             Text Splitting
                    |
                    v
          Hugging Face Embeddings
                    |
                    v
             FAISS Vector Store
                    |
                    v
              User Question
                    |
                    v
                Retriever
                    |
                    v
           Relevant Text Chunks
                    |
                    v
             Prompt Template
                    |
                    v
               Gemini LLM
                    |
                    v
             Generated Answer
                    |
                    v
              Streamlit UI
```

## 🛠️ Tech Stack

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| Streamlit | Interactive web application |
| LangChain | RAG pipeline orchestration |
| YouTube Transcript API | Transcript extraction |
| Hugging Face | Text embedding generation |
| Sentence Transformers | Multilingual embedding model |
| FAISS | Vector storage and similarity search |
| Google Gemini | LLM-based answer generation |
| Git & GitHub | Version control and source management |

## ⚙️ How It Works

### 1. Transcript Extraction
The YouTube Transcript API extracts available video transcripts.

### 2. Text Chunking
RecursiveCharacterTextSplitter divides transcripts into smaller chunks with overlapping content.

### 3. Embedding Generation
The Hugging Face Sentence Transformer model converts text chunks into numerical vector representations.

### 4. Vector Database
FAISS stores the generated embeddings and enables similarity-based retrieval.

### 5. Information Retrieval
The retriever finds relevant transcript chunks based on the user's question.

### 6. Answer Generation
Google Gemini receives the retrieved context and user question through a LangChain prompt template and generates an answer.

### 7. User Interface
Streamlit provides an interface where users can submit YouTube URLs and ask questions about video content.

## 🚀 Features

- YouTube video transcript extraction.
- Hindi and English transcript retrieval when available.
- Semantic similarity search.
- Context-based question answering.
- Multilingual embedding support.
- Interactive chatbot interface.
- Conversation history.
- Multiple video processing.

## 🔮 Future Improvements

- Support for additional languages.
- Improved retrieval using hybrid search.
- Conversation memory across sessions.
- Timestamp-based answers with video references.
- Video summarization.
- Better handling of transcript extraction errors.
- RAG evaluation using faithfulness and retrieval metrics.

## 👩‍💻 Author

**Mahak Gupta**

B.Tech – Computer Science and Engineering (AI & ML)

Interested in Artificial Intelligence, Machine Learning, Generative AI, and LLM-based applications.

---

⭐ If you find this project useful, consider giving it a star!
