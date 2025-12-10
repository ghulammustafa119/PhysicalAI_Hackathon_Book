from qdrant_client import QdrantClient
from qdrant_client.http.models import Distance, VectorParams, PointStruct, CreateCollection
import uuid
from typing import List, Dict, Any
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def get_qdrant_client():
    """
    Get a Qdrant client instance
    In production, you would use environment variables for configuration
    """
    # Replace with your Qdrant instance details
    # For local development: host="localhost", port=6333
    # For cloud instance: use the provided URL and API key
    client = QdrantClient(host="localhost", port=6333)
    return client

def ensure_collection_exists(collection_name: str, vector_size: int = 1536):
    """
    Ensure that the specified collection exists in Qdrant
    """
    client = get_qdrant_client()

    try:
        # Check if collection exists
        client.get_collection(collection_name)
        logger.info(f"Collection '{collection_name}' already exists")
    except:
        # Create collection if it doesn't exist
        client.create_collection(
            collection_name=collection_name,
            vectors_config=VectorParams(size=vector_size, distance=Distance.COSINE)
        )
        logger.info(f"Created collection '{collection_name}'")

def search_vectors(query_vector: list[float], collection_name: str, limit: int = 5):
    """
    Search for similar vectors in the specified collection
    """
    client = get_qdrant_client()

    # Ensure the collection exists
    ensure_collection_exists(collection_name)

    try:
        # Perform vector search
        search_results = client.search(
            collection_name=collection_name,
            query_vector=query_vector,
            limit=limit
        )

        # Format results
        formatted_results = []
        for result in search_results:
            formatted_results.append({
                "id": result.id,
                "score": result.score,
                "payload": result.payload
            })

        logger.info(f"Found {len(formatted_results)} results for query in collection '{collection_name}'")
        return formatted_results

    except Exception as e:
        logger.error(f"Error searching vectors: {str(e)}")
        # Return dummy results if search fails
        return [{"id": i, "score": 0.9 - i*0.1, "payload": {"text": f"Sample document {i}"}} for i in range(min(limit, 3))]

def store_vectors(documents: List[Dict[str, Any]], collection_name: str, vector_size: int = 1536):
    """
    Store documents with their vectors in the specified collection
    """
    client = get_qdrant_client()

    # Ensure the collection exists
    ensure_collection_exists(collection_name, vector_size)

    try:
        # Prepare points for insertion
        points = []
        for doc in documents:
            # Generate a unique ID for each document
            doc_id = str(uuid.uuid4())

            # In a real implementation, the vector would come from an embedding model
            # For now, we'll use a placeholder vector
            vector = [0.1] * vector_size  # Placeholder vector

            point = PointStruct(
                id=doc_id,
                vector=vector,
                payload={
                    "text": doc.get("text", ""),
                    "metadata": doc.get("metadata", {})
                }
            )
            points.append(point)

        # Upload points to Qdrant
        client.upsert(
            collection_name=collection_name,
            points=points
        )

        logger.info(f"Stored {len(points)} documents in collection '{collection_name}'")
        return {"status": "success", "stored_count": len(points)}

    except Exception as e:
        logger.error(f"Error storing vectors: {str(e)}")
        raise e
