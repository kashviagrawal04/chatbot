from fastapi import FastAPI
from fastapi import Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from database import ChatbotHistory, SessionLocal, create_or_login_user, create_tables, save_chat,seed_data
from model import get_response
from pydantic import BaseModel
from middleware.logging_middleware import LoggingMiddleware
class ChatRequest(BaseModel):
    prompt: str

class LoginRequest(BaseModel):
    name: str
    email: str
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

app=FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.add_middleware(LoggingMiddleware)
create_tables()
seed_data()
@app.post("/login")
def login(request: LoginRequest, db: Session = Depends(get_db)):
    user = create_or_login_user(
        db=db,
        name=request.name,
        email=request.email
    )

    return {
        "user_id": user.id,
        "name": user.name,
        "email": user.email
    }

from memory import memory

@app.post("/users/{user_id}/chat")
def chat(user_id: int, request: ChatRequest,db: Session = Depends(get_db)):
    # Save to short-term memory (Redis)
    memory.add_message(user_id, "user", request.prompt)

    # Save to long-term memory (DB)
    save_chat(
        db=db,
        chat=request.prompt,
        created_by=user_id,
        type="user"
    )

    bot_reply = get_response(request.prompt, user_id)

    # Save to short-term memory (Redis)
    memory.add_message(user_id, "assistant", bot_reply)

    # Save to long-term memory (DB)
    save_chat(
        db=db,
        chat=bot_reply,
        created_by=user_id,
        type="bot"
    )
    return {
        "bot_response": bot_reply
    }
@app.get("/users/{user_id}/chat")
def get_chat_history(user_id: int, db: Session = Depends(get_db)):
    chats = db.query(ChatbotHistory).filter(ChatbotHistory.created_by == user_id).order_by(ChatbotHistory.created_at).all()
    return {
        "chat_history": [
            {
                "chat": chat.chat,
                "type": chat.type,
                "created_at": chat.created_at
            }
            for chat in chats
        ]
    }

# --- Notion Integration Logic ---

import re
import json
import os
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen
from fastapi import HTTPException
from database import get_integration, save_integration
from chroma_setup import ingest_page_to_chroma

NOTION_API_KEY = os.getenv("NOTION_API_KEY")
NOTION_VERSION = "2022-06-28"

class NotionIntegrationRequest(BaseModel):
    link: str

def _notion_headers():
    if not NOTION_API_KEY:
        raise HTTPException(status_code=500, detail="Notion API key is not configured.")
    return {
        "Authorization": f"Bearer {NOTION_API_KEY}",
        "Notion-Version": NOTION_VERSION,
        "Content-Type": "application/json"
    }

def _parse_notion_error(err: HTTPError):
    try:
        body = err.read().decode("utf-8")
        data = json.loads(body)
        return data.get("message") or data.get("detail") or body
    except Exception:
        return err.reason

def _extract_notion_page_id(link: str):
    if not link:
        return None
    query_match = re.search(r"[?&]p=([0-9a-fA-F]{32})", link)
    if query_match: return query_match.group(1)
    short_app = re.search(r"https?://(?:www\.)?app\.notion\.com/p/([0-9a-fA-F]{32})(?:[/?#]|$)", link)
    if short_app: return short_app.group(1)
    hyphenated = re.search(r"([0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12})", link)
    if hyphenated: return hyphenated.group(1).replace("-", "")
    cleaned = re.sub(r"[^0-9a-fA-F]", "", link)
    if len(cleaned) >= 32: return cleaned[-32:]
    return None

def _verify_notion_page(page_id: str):
    url = f"https://api.notion.com/v1/pages/{page_id}"
    req = Request(url, headers=_notion_headers(), method="GET")
    try:
        with urlopen(req) as resp:
            return json.load(resp)
    except HTTPError as err:
        if err.code == 401: raise HTTPException(status_code=401, detail="Notion authorization failed.")
        if err.code == 404: raise HTTPException(status_code=404, detail="Notion page not found or inaccessible.")
        raise HTTPException(status_code=err.code, detail=f"Notion API error: {_parse_notion_error(err)}")
    except URLError as err:
        raise HTTPException(status_code=503, detail=f"Could not reach Notion API: {err.reason}")

def _append_notion_block(page_id: str, text: str):
    url = f"https://api.notion.com/v1/blocks/{page_id}/children"
    data = json.dumps({"children": [{"object": "block", "type": "paragraph", "paragraph": {"rich_text": [{"type": "text", "text": {"content": text}}]}}]}).encode("utf-8")
    req = Request(url, headers=_notion_headers(), data=data, method="PATCH")
    try:
        with urlopen(req) as resp:
            return json.load(resp)
    except HTTPError as err:
        raise HTTPException(status_code=err.code, detail=f"Notion API error: {_parse_notion_error(err)}")
    except URLError as err:
        raise HTTPException(status_code=503, detail=f"Could not reach Notion API: {err.reason}")

def _fetch_notion_page_content(page_id: str):
    url = f"https://api.notion.com/v1/blocks/{page_id}/children?page_size=100"
    req = Request(url, headers=_notion_headers(), method="GET")
    try:
        with urlopen(req) as resp:
            data = json.load(resp)
        blocks = data.get("results", [])
        content_lines = []
        for block in blocks:
            block_type = block.get("type")
            block_data = block.get(block_type, {})
            text_parts = block_data.get("rich_text", [])
            text = "".join(t.get("text", {}).get("content", "") for t in text_parts)
            if text: content_lines.append(text)
        return "\n".join(content_lines) if content_lines else ""
    except Exception:
        return ""

@app.post("/users/{user_id}/integrations/notion")
def add_notion_integration(user_id: int, request: NotionIntegrationRequest, db: Session = Depends(get_db)):
    link = request.link.strip()
    if not (link.startswith("https://") or link.startswith("http://")):
        raise HTTPException(status_code=400, detail="Invalid URL")
    
    page_id = _extract_notion_page_id(link)
    if not page_id:
        raise HTTPException(status_code=400, detail="Could not extract Notion page ID.")
    
    _verify_notion_page(page_id)
    _append_notion_block(page_id, "Lumen has successfully connected to this page.")
    
    # Ingest the content into our RAG ChromaDB!
    content = _fetch_notion_page_content(page_id)
    if content:
        ingest_page_to_chroma(page_id, content)

    existing = get_integration(db, user_id, "notion")
    config = json.dumps({"link": link, "page_id": page_id})
    if existing:
        existing.config = config
        db.commit()
        return {"status": "updated", "integration_id": existing.id}

    integ = save_integration(db, user_id, "notion", config)
    return {"status": "created", "integration_id": integ.id}

@app.get("/users/{user_id}/integrations/notion")
def get_notion_integration(user_id: int, db: Session = Depends(get_db)):
    integ = get_integration(db, user_id, "notion")
    if not integ:
        return {"connected": False}
    return {"connected": True, "config": json.loads(integ.config)}