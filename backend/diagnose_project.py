import os
import sys
from pathlib import Path

# Add backend to path
sys.path.append(str(Path(__file__).resolve().parent))

from app.core.config import settings
from app.ingestion.vector_store import vector_store
from sqlalchemy import create_engine, text
from langchain_openai import ChatOpenAI

def test_db():
    print("--- Testing Postgres ---")
    try:
        engine = create_engine(settings.get_database_url)
        with engine.connect() as conn:
            result = conn.execute(text("SELECT 1"))
            print(f"Postgres OK: {result.fetchone()}")
    except Exception as e:
        print(f"Postgres FAILED: {e}")

def test_qdrant():
    print("\n--- Testing Qdrant ---")
    try:
        collections = vector_store.client.get_collections()
        print(f"Qdrant Collections: {collections}")
        
        collection_name = "enterprise_rag_docs"
        if not vector_store.client.collection_exists(collection_name):
            print(f"Collection '{collection_name}' DOES NOT EXIST. Creating it...")
            vector_store.create_collection(collection_name)
            print(f"Collection '{collection_name}' created.")
        else:
            print(f"Collection '{collection_name}' exists.")
    except Exception as e:
        print(f"Qdrant FAILED: {e}")

def test_openai():
    print("\n--- Testing OpenAI ---")
    try:
        if not settings.OPENAI_API_KEY:
            print("OpenAI API Key is MISSING in settings.")
            return
            
        llm = ChatOpenAI(openai_api_key=settings.OPENAI_API_KEY)
        response = llm.invoke("Hi")
        print(f"OpenAI OK. Response length: {len(response.content)}")
    except Exception as e:
        print(f"OpenAI FAILED: {e}")

if __name__ == "__main__":
    print(f"Working Directory: {os.getcwd()}")
    print(f".env point: {settings.model_config.get('env_file')}")
    test_db()
    test_qdrant()
    test_openai()
