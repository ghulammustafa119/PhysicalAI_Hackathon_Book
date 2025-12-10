from backend.src.services.vector_db import store_vectors, get_qdrant_client
from backend.src.services.database import get_db
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def ingest_data(data: list[dict], collection_name: str = "physical_ai_docs"):
    """
    Ingest data into the vector database
    """
    logger.info(f"Starting ingestion of {len(data)} documents into collection '{collection_name}'")

    try:
        # Store vectors in Qdrant
        result = store_vectors(data, collection_name)

        logger.info(f"Successfully ingested {result['stored_count']} documents")
        return result
    except Exception as e:
        logger.error(f"Error during data ingestion: {str(e)}")
        raise e

def chunk_text(text: str, chunk_size: int = 1000, overlap: int = 100) -> list[str]:
    """
    Simple text chunking function to break large documents into smaller pieces
    """
    chunks = []
    start = 0

    while start < len(text):
        end = start + chunk_size

        # If we're near the end, just take the rest
        if end >= len(text):
            chunks.append(text[start:])
            break

        # Find a good break point (space) to avoid cutting words
        while end > start and text[end] != ' ' and end < len(text):
            end -= 1

        # If we couldn't find a space, just take the chunk
        if end == start:
            end = start + chunk_size
            chunks.append(text[start:end])
        else:
            chunks.append(text[start:end])

        start = end - overlap  # Move with overlap

    return chunks
