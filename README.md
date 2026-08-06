# 📝 Lumen: Your Notion Assistant

A highly advanced, production-ready **Retrieval-Augmented Generation (RAG)** chatbot built to serve as your personal task setup and productivity assistant. It natively integrates with Notion, leveraging a combination of short-term and long-term memory, semantic search, and dual-LLM fallback to provide lightning-fast, highly accurate responses based entirely on your connected notes.

## ✨ Features
- **Dynamic Notion Integration:** Connect Notion pages seamlessly via the UI. Your pages are fetched dynamically, and a confirmation comment is written back to Notion automatically!
- **Advanced RAG Pipeline:** As soon as you link a page, it is chunked using `langchain-text-splitters`, embedded with `sentence-transformers` (`all-MiniLM-L6-v2`), and pushed to a persistent `ChromaDB` vector store for precise, context-aware semantic search.
- **Dual Memory System:** 
  - **Short-Term Memory:** Uses **Redis** to cache and instantly retrieve current conversational context.
  - **Long-Term Memory:** Uses **PostgreSQL/SQLite** to persistently store chat logs and user profiles.
- **Dual-LLM Engine:** Powered by **Google Gemini (2.5 Flash)** for blistering fast reasoning, with an automatic fallback to **Groq** if Gemini is unavailable.
- **Premium UI:** A custom-built, modern frontend featuring **Glassmorphism**, smooth slide-in animations, auto-scrolling, bounding typing indicators, and built-in integration modals.

## 🛠️ Tech Stack
- **Backend:** FastAPI, Python, SQLAlchemy
- **Notion SDK:** `notion-client`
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
- A **Notion Internal Integration Secret** (Create one at [notion.so/my-integrations](https://www.notion.so/my-integrations)).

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
NOTION_API_KEY=your_notion_integration_secret_here
DATABASE_URL=sqlite:///./test.db
```

### 4. Start the Server
Start the FastAPI backend:
```bash
uvicorn apis:app --reload
```

### 5. Access the App
1. Open `frontend/login.html` in your web browser. 
2. Enter your name and email to login.
3. Click the **Connect** button in the chat interface.
4. Paste a shared Notion page URL (make sure you have added your integration to the page as a connection in Notion via the `...` menu).
5. Start chatting! The RAG pipeline will instantly analyze your linked notes to help organize your life.
