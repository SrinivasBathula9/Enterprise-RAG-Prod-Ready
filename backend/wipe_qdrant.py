from qdrant_client import QdrantClient
from app.core.config import settings

client = QdrantClient(url=settings.QDRANT_URL, api_key=settings.QDRANT_API_KEY)
collection_name = "enterprise_rag_docs"

try:
    if client.collection_exists(collection_name):
        client.delete_collection(collection_name)
        print(f"Collection '{collection_name}' deleted.")
    else:
        print(f"Collection '{collection_name}' did not exist.")
except Exception as e:
    print(f"Error: {e}")
