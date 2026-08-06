import os
from dotenv import load_dotenv
from google import genai
from chroma_search import get_context   
from memory import memory
import openai

load_dotenv()

gemini_client = genai.Client(api_key=os.getenv("API_KEY"))
groq_client = openai.OpenAI(
    base_url="https://api.groq.com/openai/v1",
    api_key=os.environ.get("GROQ_API_KEY")
)

def get_response(prompt: str, user_id: int):
    # Retrieve relevant context from Notion chunks in ChromaDB
    rag_context = get_context(prompt)
    
    # Retrieve short-term memory (chat history) for this user
    history = memory.get_history(user_id)
    history_str = ""
    if history:
        history_str = "\n".join([f"{msg['role'].capitalize()}: {msg['content']}" for msg in history])
    else:
        history_str = "No prior conversation."

    context = f"""
    === RELEVANT NOTION KNOWLEDGE ===
    {rag_context}
    
    === CHAT HISTORY ===
    {history_str}
    """
    
    final_prompt = f"""

You are a highly capable and intelligent Productivity & Notion Assistant.
Your goal is to help the user manage their tasks, synthesize their notes, and recall information from their "Second Brain" (their Notion workspace).

You have access to the user's Notion knowledge base via semantic search. The relevant notes and documents retrieved for this specific question are provided below in the "RELEVANT NOTION KNOWLEDGE" section.

IMPORTANT RULES:

1. ALWAYS base your answers on the "RELEVANT NOTION KNOWLEDGE" if it contains the answer.
2. If the user asks about something that is not in the knowledge base, do not invent answers. Instead, politely state that you cannot find any information about that in their Notion workspace.
3. Consider the "CHAT HISTORY" to maintain context in the conversation.
4. Keep your answers concise, well-structured, and helpful. Use markdown bullet points and bold text to make your responses readable.
5. If the user greets you, respond: "Hello! I am your Notion Productivity Assistant. How can I help you organize your work today?"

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