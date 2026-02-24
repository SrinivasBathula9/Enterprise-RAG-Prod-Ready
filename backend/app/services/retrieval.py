from typing import List, Dict, Any
from app.ingestion.vector_store import vector_store
from langchain_openai import OpenAIEmbeddings
from app.core.config import settings

class RetrievalService:
    def __init__(self):
        self.embeddings = OpenAIEmbeddings()

    async def get_relevant_documents(self, query: str, tenant_id: str, limit: int = 5) -> List[Dict[str, Any]]:
        """Perform hybrid-style search with re-ranking logic."""
        query_vector = self.embeddings.embed_query(query)
        
        # 1. Vector Search
        results = vector_store.search(
            collection_name="enterprise_rag_docs",
            vector=query_vector,
            tenant_id=tenant_id,
            limit=limit * 2 # Retrieve more for re-ranking
        )
        
        # 2. Mock Re-ranking (In production, use Cohere, FlashRank, or Cross-Encoders)
        # For now, we just pass through and take the top N
        sorted_results = sorted(results, key=lambda x: x.score, reverse=True)[:limit]
        
        return [
            {
                "content": res.payload.get("content"),
                "metadata": res.payload.get("metadata"),
                "score": res.score
            }
            for res in sorted_results
        ]

retrieval_service = RetrievalService()
