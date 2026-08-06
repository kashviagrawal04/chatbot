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