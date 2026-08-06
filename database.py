from datetime import datetime
import os
from sqlalchemy import create_engine, Column, Integer, String, DateTime, Text, ForeignKey
from sqlalchemy.orm import declarative_base, sessionmaker, Session
from dotenv import load_dotenv

Base = declarative_base()
load_dotenv()
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./test.db")
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine)

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255))
    email = Column(String(255))
    password = Column(String(255))

class ChatbotHistory(Base):
    __tablename__ = "chatbot_history"
    id = Column(Integer, primary_key=True, index=True)
    chat = Column(Text)
    created_at = Column(DateTime)
    created_by = Column(Integer, ForeignKey("users.id"))
    type = Column(String(255))

class Integration(Base):
    __tablename__ = "integrations"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    provider = Column(String(255))
    config = Column(Text)
    created_at = Column(DateTime)
def create_tables():
    Base.metadata.create_all(bind=engine)

def create_or_login_user(db: Session, name: str, email: str):
    user = db.query(User).filter(User.email == email).first()
    if user:
        return user

    user = User(name=name, email=email, password="")
    db.add(user)
    db.commit()
    db.refresh(user)
    return user

def save_chat(db: Session, chat: str, created_by: int, type: str):
    new_chat = ChatbotHistory(
        chat=chat,
        created_by=created_by,
        type=type,
        created_at=datetime.now()
    )
    db.add(new_chat)
    db.commit()
    db.refresh(new_chat)
    return new_chat

def save_integration(db: Session, user_id: int, provider: str, config: str):
    new = Integration(
        user_id=user_id,
        provider=provider,
        config=config,
        created_at=datetime.now()
    )
    db.add(new)
    db.commit()
    db.refresh(new)
    return new

def get_integration(db: Session, user_id: int, provider: str):
    return db.query(Integration).filter(Integration.user_id == user_id, Integration.provider == provider).first()

def seed_data():
    # Deprecated: No longer seeding jewellery data. Notion integration replaces this.
    pass
