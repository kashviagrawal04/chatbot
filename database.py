from datetime import datetime
import os
from sqlalchemy import VARCHAR, create_engine, Column, Integer, String, DateTime,Text,ForeignKey,DECIMAL
from sqlalchemy.orm import declarative_base
from sqlalchemy.orm import sessionmaker
from sqlalchemy.orm import Session
from dotenv import load_dotenv
Base=declarative_base()
load_dotenv()
DATABASE_URL=os.getenv("DATABASE_URL")
SECRET_KEY = os.getenv("SECRET_KEY")
ALGORITHM = os.getenv("ALGORITHM")
ACCESS_TOKEN_EXPIRE_MINUTES = int(
    os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES")
)
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine)
db=SessionLocal()
#this is a sqlalchemy class that defines the structure of the users table in the database. It has four columns: id (the primary key), name, email, and password.
class User(Base):
    __tablename__="users"
    id=Column(Integer,primary_key=True,index=True)
    name=Column(String(255))
    email=Column(String(255))
    password=Column(String(255))
class ChatbotHistory(Base):
    __tablename__ = "chatbot_history"

    id = Column(Integer, primary_key=True, index=True)
    chat = Column(Text)
    created_at = Column(DateTime)
    created_by = Column(Integer, ForeignKey("users.id"))
    type = Column(String(255))
class Product(Base):
    __tablename__="products"
    id=Column(Integer,primary_key=True,index=True)
    name=Column(String(255))
    category=Column(String(255))
    price=Column(Integer)
    purity = Column(VARCHAR(20))
    weight = Column(DECIMAL(10, 2))
class FAQ(Base):
    __tablename__="faqs"
    id=Column(Integer,primary_key=True,index=True)
    question=Column(Text)
    answer=Column(Text)
class Policies(Base):
    __tablename__="policies"
    id=Column(Integer,primary_key=True,index=True)
    title=Column(String(255))
    content=Column(Text)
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
def seed_data():
    products = [
    Product(name="Gold Necklace", category="Jewelry", price=120000, purity="24K", weight=15.00),
    Product(name="Diamond Ring", category="Jewelry", price=250000, purity="18K", weight=5.00),
    Product(name="Silver Bracelet", category="Jewelry", price=50000, purity="925 Silver", weight=20.00),
    Product(name="Gold Bangles", category="Jewelry", price=180000, purity="22K", weight=25.00),
    Product(name="Platinum Ring", category="Jewelry", price=150000, purity="95% Platinum", weight=6.00),
    Product(name="Diamond Necklace", category="Jewelry", price=450000, purity="18K", weight=12.00),
    Product(name="Silver Anklet", category="Jewelry", price=12000, purity="925 Silver", weight=18.00),
    Product(name="Pearl Earrings", category="Jewelry", price=30000, purity="18K", weight=4.00),
    Product(name="Rose Gold Bracelet", category="Jewelry", price=95000, purity="18K", weight=10.00),
    Product(name="Men's Gold Chain", category="Jewelry", price=210000, purity="22K", weight=30.00),
    Product(name="Diamond Stud Earrings", category="Jewelry", price=110000, purity="18K", weight=3.50),
    Product(name="Temple Necklace Set", category="Jewelry", price=350000, purity="22K", weight=40.00),
    Product(name="Kids Gold Bracelet", category="Jewelry", price=25000, purity="22K", weight=4.50),
    Product(name="Silver Toe Ring", category="Jewelry", price=3500, purity="925 Silver", weight=2.00),
    Product(name="Engagement Ring", category="Jewelry", price=175000, purity="18K", weight=5.50)
    ]

    faqs = [
        FAQ(
            question="What is the return policy?",
            answer="Items can be returned within 30 days of purchase with the original invoice and packaging."
        ),
        FAQ(
            question="Do you offer free shipping?",
            answer="Yes, free shipping is available on all orders above $100."
        ),
        FAQ(
            question="How can I contact customer support?",
            answer="You can contact us via phone, email, or live chat during business hours."
        ),
        FAQ(
            question="What gold purities do you offer?",
            answer="We offer jewelry in 18K, 22K, and 24K gold."
        ),
        FAQ(
            question="What does 925 silver mean?",
            answer="925 silver means the jewelry contains 92.5% pure silver and 7.5% alloy metals."
        ),
        FAQ(
            question="Are your diamonds certified?",
            answer="Yes, our diamonds are certified by reputed laboratories such as GIA and IGI."
        ),
        FAQ(
            question="Do you provide customization services?",
            answer="Yes, we offer custom jewelry design and engraving services."
        ),
        FAQ(
            question="How long does delivery take?",
            answer="Delivery typically takes 3-7 business days depending on location."
        ),
        FAQ(
            question="Can I exchange my jewelry?",
            answer="Yes, exchange is available subject to our exchange policy."
        ),
        FAQ(
            question="How should I clean my jewelry?",
            answer="Use a soft cloth and mild soap solution. Avoid harsh chemicals."
        ),
        FAQ(
            question="Do you offer EMI options?",
            answer="Yes, EMI options are available through selected banks and payment providers."
        ),
        FAQ(
            question="How can I verify gold purity?",
            answer="All our gold jewelry comes with BIS Hallmark certification."
        ),
        FAQ(
            question="What is a hallmark?",
            answer="A hallmark is an official certification that verifies the purity of precious metals."
        ),
        FAQ(
            question="What is the difference between 22K and 24K gold?",
            answer="24K gold is 99.9% pure while 22K gold contains approximately 91.6% pure gold mixed with other metals for durability."
        ),
        FAQ(
            question="Do you provide jewelry insurance?",
            answer="We can assist customers with insurance valuation certificates."
        )
    ]

    policies = [
        Policies(
            title="Privacy Policy",
            content="We protect customer information and never sell personal data to third parties."
        ),
        Policies(
            title="Terms of Service",
            content="Customers agree to our terms and conditions while using our website and services."
        ),
        Policies(
            title="Refund Policy",
            content="Refund requests can be submitted within 30 days of receiving the product."
        ),
        Policies(
            title="Exchange Policy",
            content="Jewelry can be exchanged within 15 days if unused and accompanied by the original invoice."
        ),
        Policies(
            title="Shipping Policy",
            content="Orders are processed within 1-2 business days and shipped through insured courier services."
        ),
        Policies(
            title="Warranty Policy",
            content="Manufacturing defects are covered under our one-year warranty."
        ),
        Policies(
            title="Buyback Policy",
            content="Customers can sell eligible jewelry back to us based on prevailing metal rates and quality inspection."
        ),
        Policies(
            title="Customization Policy",
            content="Customized jewelry orders cannot be cancelled once production begins."
        ),
        Policies(
            title="Repair Policy",
            content="We offer repair and maintenance services for eligible jewelry items."
        ),
        Policies(
            title="Certification Policy",
            content="All gold jewelry is BIS Hallmarked and diamonds are sold with certification where applicable."
        )
    ]
    db.add_all(products)
    db.add_all(faqs)
    db.add_all(policies)
    db.commit()
    db.close()
