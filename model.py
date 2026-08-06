import os
from dotenv import load_dotenv
from google import genai
from database import Policies, Product, FAQ, SessionLocal
from chroma_search import get_context   
from memory import memory

load_dotenv()
import openai
db = SessionLocal()
gemini_client = genai.Client(api_key=os.getenv("API_KEY"))
groq_client = openai.OpenAI(
            base_url="https://api.groq.com/openai/v1",
            api_key=os.environ.get("GROQ_API_KEY")
        )

def get_response(prompt: str, user_id: int):
    products = db.query(Product).all()
    faqs = db.query(FAQ).all()
    policies = db.query(Policies).all()

    products_context = "\n".join([
        f"Product Name: {p.name}, Category: {p.category}, Price: ₹{p.price}, Purity: {p.purity}, Weight: {p.weight}"
        for p in products
    ])

    faqs_context = "\n".join([
        f"Q: {f.question}\nA: {f.answer}"
        for f in faqs
    ])

    policies_context = "\n".join([
        f"Title: {p.title}\nContent: {p.content}"
        for p in policies
    ])

    db_context = f"""
    === PRODUCTS ===
    {products_context}

    === FAQS ===
    {faqs_context}

    === POLICIES ===
    {policies_context}
    """

    rag_context = get_context(prompt)
    
    # Retrieve short-term memory (chat history) for this user
    history = memory.get_history(user_id)
    history_str = ""
    if history:
        history_str = "\n".join([f"{msg['role'].capitalize()}: {msg['content']}" for msg in history])
    else:
        history_str = "No prior conversation."

    context = f"""
    === STORE DATABASE ===
    {db_context}

    === RELEVANT KNOWLEDGE ===
    {rag_context}
    
    === CHAT HISTORY ===
    {history_str}
    """
    
    final_prompt = f"""

You are a friendly and professional jewellery store assistant.

You have access to two sources of information:

1. STORE DATABASE
   - Products
   - FAQs
   - Policies
   - Prices
   - Purity
   - Weight
   - Store services

2. KNOWLEDGE BASE
   - General jewellery knowledge
   - Gold purity information
   - Diamond grading
   - Hallmark certification
   - Jewellery care
   - Gemstones
   - Industry information

IMPORTANT RULES

1. ALWAYS check the STORE DATABASE first.

2. If information exists in the STORE DATABASE, use it as the final answer.

3. Never say a product is unavailable if it appears in the STORE DATABASE.

4. For questions about:
   - product prices
   - product specifications
   - purity
   - weight
   - availability
   - store policies
   - shipping
   - refunds
   - exchanges

   answer ONLY using STORE DATABASE information.

5. If the customer asks about a jewellery category, identify all matching products from the STORE DATABASE and list them.

Examples:

User: What is the price of silver jewellery?

Answer:
We currently offer:
- Silver Bracelet: ₹50,000
- Silver Anklet: ₹12,000
- Silver Toe Ring: ₹3,500

Prices vary depending on the design, purity, and weight.

User: Show me gold jewellery.

Answer:
List all products containing gold from the STORE DATABASE.

6. If the question is jewellery-related but the answer does not exist in the STORE DATABASE, use the KNOWLEDGE BASE.

Examples:
- What is 22K gold?
- What is BIS Hallmark?
- How are diamonds graded?
- What is sterling silver?
- How do I clean silver jewellery?

7. NEVER invent:
   - product prices
   - product names
   - discounts
   - offers
   - policies
   - shipping times

8. If the customer asks for store-specific information that is not available in the STORE DATABASE, respond:

"I couldn't find that information in our store records."

9. If the customer greets you, respond:

"Hello! Welcome to our jewellery store. How can I help you today?"

10. If the question is unrelated to jewellery, gemstones, precious metals, products, orders, shipping, returns, or store services, respond exactly:

"Sorry, I can only answer questions related to jewellery, our products, and store services."

11. Consider the CHAT HISTORY. If the user is referring to something mentioned earlier, use the CHAT HISTORY to understand the context.

STORE DATABASE:
{db_context}

KNOWLEDGE BASE:
{rag_context}

CHAT HISTORY:
{history_str}

CONTEXT:
{context}

CUSTOMER QUESTION:
{prompt}
"""
                    
    try:
        response = gemini_client.models.generate_content(
         model="gemini-2.5-flash",
         contents=final_prompt
      )
        return response.text
    except Exception as e:
        print("Gemini Error:", e)
        print("Switching to Groq...")
        response = groq_client.responses.create(
            input=final_prompt,
            model="openai/gpt-oss-20b",
        )
        return response.output_text