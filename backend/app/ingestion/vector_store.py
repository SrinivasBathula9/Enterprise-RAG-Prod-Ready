from qdrant_client import QdrantClient
from qdrant_client.http import models
from app.core.config import settings
from typing import List, Dict, Any

class VectorStore:
    def __init__(self):
        self.client = QdrantClient(url=settings.QDRANT_URL, api_key=settings.QDRANT_API_KEY)

    def create_collection(self, collection_name: str, vector_size: int = 384):
        """Create a new collection with optimized HNSW and Quantization settings."""
        if not self.client.collection_exists(collection_name):
            self.client.create_collection(
                collection_name=collection_name,
                vectors_config=models.VectorParams(
                    size=vector_size, 
                    distance=models.Distance.COSINE,
                    on_disk=True # Enable on-disk vectors for memory efficiency
                ),
                hnsw_config=models.HnswConfigDiff(
                    m=32,
                    ef_construct=200
                ),
                quantization_config=models.ScalarQuantization(
                    scalar=models.ScalarQuantizationConfig(
                        type=models.ScalarType.INT8,
                        quantile=0.99,
                        always_ram=True
                    )
                )
            )

    def upsert_documents(self, collection_name: str, points: List[models.PointStruct]):
        """Upsert points into the collection."""
        self.create_collection(collection_name)
        self.client.upsert(
            collection_name=collection_name,
            points=points
        )

    def search(self, collection_name: str, vector: List[float], tenant_id: str, limit: int = 5):
        """Search for similar vectors with tenant isolation and optimized search params."""
        return self.client.search(
            collection_name=collection_name,
            query_vector=vector,
            query_filter=models.Filter(
                must=[
                    models.FieldCondition(
                        key="metadata.tenant_id",
                        match=models.MatchValue(value=tenant_id)
                    )
                ]
            ),
            search_params=models.SearchParams(
                quantization=models.QuantizationSearchParams(
                    ignore=False,
                    rescore=True,
                    oversampling=2.0
                )
            ),
            limit=limit
        )

vector_store = VectorStore()
