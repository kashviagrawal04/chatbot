import chromadb
from database import Policies, Product, FAQ, SessionLocal
from chromadb.utils import embedding_functions
from langchain_text_splitters import RecursiveCharacterTextSplitter

# Use sentence-transformers for better embeddings instead of default Chroma
sentence_transformer_ef = embedding_functions.SentenceTransformerEmbeddingFunction(model_name="all-MiniLM-L6-v2")

client = chromadb.PersistentClient(path="./chroma_db")
# Delete existing to recreate with new embeddings
try:
    client.delete_collection("jewellery_collection")
except Exception:
    pass

collection = client.create_collection(
    name="jewellery_collection", 
    embedding_function=sentence_transformer_ef
)

db = SessionLocal()
products = db.query(Product).all()
faqs = db.query(FAQ).all()
policies = db.query(Policies).all()
documents = []
ids = []

text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=500,
    chunk_overlap=50,
    length_function=len,
    is_separator_regex=False,
)

def add_to_docs(raw_text: str, base_id: str):
    chunks = text_splitter.split_text(raw_text)
    for i, chunk in enumerate(chunks):
        documents.append(chunk)
        ids.append(f"{base_id}_chunk_{i}")

for product in products:
    text = f"""Product Name: {product.name}
Category: {product.category}
Price: {product.price}
Purity: {product.purity}
Weight: {product.weight}"""
    add_to_docs(text, f"product_{product.id}")

for faq in faqs:
    text = f"""Question: {faq.question}
Answer: {faq.answer}"""
    add_to_docs(text, f"faq_{faq.id}")

for policy in policies:
    text = f"""Title: {policy.title}
Content: {policy.content}"""
    add_to_docs(text, f"policy_{policy.id}")

print(f"Adding {len(documents)} chunks to ChromaDB...")
batch_size = 100
for i in range(0, len(documents), batch_size):
    collection.add(
        documents=documents[i:i+batch_size], 
        ids=ids[i:i+batch_size]
    )
print("Done!")