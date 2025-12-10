import os
from typing import Optional
from qdrant_client import QdrantClient
from qdrant_client.http import models
from qdrant_client.http.models import Distance, VectorParams
from src.config.qdrant-config import QdrantConfig


class QdrantService:
    """
    Service class for managing Qdrant vector database operations
    """

    def __init__(self):
        self.config = QdrantConfig()
        self.client = self._initialize_client()
        self.collection_name = self.config.QDRANT_COLLECTION_NAME
        self.vector_size = self.config.QDRANT_VECTOR_SIZE

    def _initialize_client(self) -> QdrantClient:
        """
        Initialize Qdrant client based on environment configuration
        """
        connection_params = self.config.get_connection_params()

        if self.config.is_remote():
            # Use remote Qdrant instance
            return QdrantClient(**connection_params)
        else:
            # Use local Qdrant instance (for development)
            return QdrantClient(
                host=self.config.QDRANT_HOST,
                port=self.config.QDRANT_PORT,
                timeout=self.config.QDRANT_TIMEOUT
            )

    def ensure_collection_exists(self) -> bool:
        """
        Ensure the required collection exists with proper configuration
        """
        try:
            # Check if collection exists
            collections = self.client.get_collections()
            collection_names = [c.name for c in collections.collections]

            if self.collection_name not in collection_names:
                # Create collection with specified vector parameters
                self.client.create_collection(
                    collection_name=self.collection_name,
                    vectors_config=VectorParams(
                        size=self.vector_size,
                        distance=Distance.COSINE
                    )
                )
                print(f"Created Qdrant collection: {self.collection_name}")
            else:
                print(f"Qdrant collection already exists: {self.collection_name}")

            return True
        except Exception as e:
            print(f"Error ensuring collection exists: {e}")
            return False

    def add_vectors(self, vectors: list, payloads: list, ids: Optional[list] = None):
        """
        Add vectors to the collection
        """
        try:
            if ids is None:
                # Generate IDs if not provided
                ids = list(range(len(vectors)))

            self.client.upsert(
                collection_name=self.collection_name,
                points=models.Batch(
                    ids=ids,
                    vectors=vectors,
                    payloads=payloads
                )
            )
            return True
        except Exception as e:
            print(f"Error adding vectors: {e}")
            return False

    def search_vectors(self, vector: list, limit: int = 10, filters: Optional[dict] = None):
        """
        Search for similar vectors
        """
        try:
            # Convert filters to Qdrant filter format if provided
            qdrant_filter = None
            if filters:
                filter_conditions = []
                for key, value in filters.items():
                    filter_conditions.append(
                        models.FieldCondition(
                            key=key,
                            match=models.MatchValue(value=value)
                        )
                    )
                if filter_conditions:
                    qdrant_filter = models.Filter(must=filter_conditions)

            results = self.client.search(
                collection_name=self.collection_name,
                query_vector=vector,
                limit=limit,
                query_filter=qdrant_filter
            )
            return results
        except Exception as e:
            print(f"Error searching vectors: {e}")
            return []

    def delete_vectors(self, ids: list):
        """
        Delete vectors by IDs
        """
        try:
            self.client.delete(
                collection_name=self.collection_name,
                points_selector=models.PointIdsList(
                    points=ids
                )
            )
            return True
        except Exception as e:
            print(f"Error deleting vectors: {e}")
            return False


# Singleton instance
qdrant_service = QdrantService()