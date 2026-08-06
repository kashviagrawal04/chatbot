# 💎 GTS Jewellery Assistant

A highly advanced, production-ready **Retrieval-Augmented Generation (RAG)** chatbot built for a jewellery store. It uses a combination of short-term and long-term memory, semantic search, and dual-LLM fallback to provide lightning-fast, highly accurate responses.

## ✨ Features
- **Advanced RAG Pipeline:** Uses `ChromaDB`, `sentence-transformers` (`all-MiniLM-L6-v2`), and `langchain-text-splitters` for precise, context-aware semantic search over product databases, policies, and FAQs.
- **Dual Memory System:** 
  - **Short-Term Memory:** Uses **Redis** to cache and instantly retrieve current conversational context.
  - **Long-Term Memory:** Uses **PostgreSQL/SQLite** to persistently store chat logs and user data.
- **Dual-LLM Engine:** Powered by **Google Gemini (1.5 Flash)** for blistering fast reasoning, with an automatic fallback to **Groq** if Gemini is unavailable.
- **Premium UI:** A custom-built, modern frontend featuring **Glassmorphism**, smooth slide-in animations, auto-scrolling, and bouncing typing indicators.

## 🛠️ Tech Stack
- **Backend:** FastAPI, Python, SQLAlchemy
- **Database / Memory:** Redis, SQLite/Postgres
- **Vector Store:** ChromaDB
- **Embeddings:** Sentence Transformers
- **LLMs:** Google Generative AI (Gemini), Groq API
- **Frontend:** HTML, Vanilla CSS, Vanilla JS

## 🚀 Quickstart Guide

### 1. Prerequisites
Ensure you have the following installed on your machine:
- Python 3.9+
- A running **Redis** server (default port `6379`).

### 2. Install Dependencies
Clone the repository and install the required Python packages:
```bash
git clone https://github.com/kashviagrawal04/chatbot.git
cd chatbot
pip install -r requirements.txt
```

### 3. Environment Variables
Create a `.env` file in the root directory and add your API keys:
```env
API_KEY=your_gemini_api_key_here
GROQ_API_KEY=your_groq_api_key_here
DATABASE_URL=sqlite:///./test.db
```

### 4. Initialize the Database & Embeddings
Run the following script to create the initial database tables and generate the Vector Embeddings for the products, policies, and FAQs.
```bash
python chroma_setup.py
```

### 5. Start the Server
Start the FastAPI backend:
```bash
uvicorn apis:app --reload
```

### 6. Access the App
Open `frontend/login.html` in your web browser. Enter your name and email to begin chatting with the GTS Assistant!
