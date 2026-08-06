import os
import chromadb
from chromadb.utils import embedding_functions
from langchain_text_splitters import RecursiveCharacterTextSplitter
from notion_client import Client
from dotenv import load_dotenv

load_dotenv()

NOTION_API_KEY = os.getenv("NOTION_API_KEY")

if not NOTION_API_KEY:
    print("ERROR: NOTION_API_KEY is not set in your .env file.")
    exit(1)

notion = Client(auth=NOTION_API_KEY)

# Use sentence-transformers for better embeddings
sentence_transformer_ef = embedding_functions.SentenceTransformerEmbeddingFunction(model_name="all-MiniLM-L6-v2")

client = chromadb.PersistentClient(path="./chroma_db")
# Delete existing collection to recreate with new Notion data
try:
    client.delete_collection("notion_collection")
except Exception:
    pass

collection = client.create_collection(
    name="notion_collection", 
    embedding_function=sentence_transformer_ef
)

text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=500,
    chunk_overlap=50,
    length_function=len,
    is_separator_regex=False,
)

documents = []
ids = []

def extract_text_from_block(block):
    text = ""
    block_type = block.get("type")
    if block_type and block_type in block:
        rich_text = block[block_type].get("rich_text", [])
        for rt in rich_text:
            text += rt.get("plain_text", "") + " "
    return text.strip()

def fetch_all_pages():
    print("Fetching pages from Notion...")
    pages = []
    has_more = True
    start_cursor = None
    
    while has_more:
        response = notion.search(
            query="", 
            filter={"value": "page", "property": "object"},
            start_cursor=start_cursor
        )
        pages.extend(response.get("results", []))
        has_more = response.get("has_more", False)
        start_cursor = response.get("next_cursor", None)
        
    return pages

def process_notion_data():
    pages = fetch_all_pages()
    print(f"Found {len(pages)} pages. Fetching content...")

    for page in pages:
        page_id = page["id"]
        
        # Get page title (heuristic)
        title = "Untitled"
        if "properties" in page:
            for prop_name, prop_data in page["properties"].items():
                if prop_data.get("type") == "title":
                    title_parts = prop_data.get("title", [])
                    if title_parts:
                        title = title_parts[0].get("plain_text", "Untitled")
                    break

        print(f"Processing Page: {title}")
        
        # Fetch blocks (content) of the page
        try:
            blocks = notion.blocks.children.list(block_id=page_id).get("results", [])
        except Exception as e:
            print(f"Could not fetch blocks for page {title}: {e}")
            continue
            
        full_text = f"Page Title: {title}\n\n"
        for block in blocks:
            text = extract_text_from_block(block)
            if text:
                full_text += text + "\n"
                
        # Split text into chunks
        chunks = text_splitter.split_text(full_text)
        for i, chunk in enumerate(chunks):
            documents.append(chunk)
            ids.append(f"notion_{page_id}_chunk_{i}")

def get_collection():
    client = chromadb.PersistentClient(path="./chroma_db")
    sentence_transformer_ef = embedding_functions.SentenceTransformerEmbeddingFunction(model_name="all-MiniLM-L6-v2")
    return client.get_or_create_collection(
        name="notion_collection", 
        embedding_function=sentence_transformer_ef
    )

def ingest_page_to_chroma(page_id: str, content: str):
    """Dynamically chunk and ingest a single Notion page into ChromaDB."""
    collection = get_collection()
    chunks = text_splitter.split_text(content)
    
    if not chunks:
        return
        
    documents = []
    ids = []
    for i, chunk in enumerate(chunks):
        documents.append(chunk)
        ids.append(f"notion_{page_id}_chunk_{i}")
        
    collection.upsert(
        documents=documents,
        ids=ids
    )

if __name__ == "__main__":
    process_notion_data()
    
    if not documents:
        print("No documents found in Notion. Did you share pages with your integration?")
        exit(0)

    print(f"Adding {len(documents)} chunks to ChromaDB...")
    batch_size = 100
    for i in range(0, len(documents), batch_size):
        collection.add(
            documents=documents[i:i+batch_size], 
            ids=ids[i:i+batch_size]
        )
    print("Done! Notion database successfully indexed.")