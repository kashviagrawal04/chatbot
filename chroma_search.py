import chromadb
from chromadb.utils import embedding_functions

# Use the same sentence-transformers model
sentence_transformer_ef = embedding_functions.SentenceTransformerEmbeddingFunction(model_name="all-MiniLM-L6-v2")

client = chromadb.PersistentClient(path="./chroma_db")

collection = client.get_collection(
    name="jewellery_collection",
    embedding_function=sentence_transformer_ef
)

def get_context(question: str):
    results = collection.query(
        query_texts=[question],
        n_results=5
    )

    if results and results["documents"] and results["documents"][0]:
        documents = results["documents"][0]
        return "\n---\n".join(documents)
    return ""