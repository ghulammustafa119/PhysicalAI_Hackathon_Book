from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Dict, Any
import logging
from backend.src.services.vector_db import search_vectors, get_qdrant_client
from backend.src.services.data_ingestion import ingest_data
from backend.src.services.database import get_db

router = APIRouter()

class Query(BaseModel):
    text: str

class Document(BaseModel):
    text: str
    metadata: Dict[str, Any] = {}

class IngestRequest(BaseModel):
    documents: List[Document]

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@router.post("/query")
async def rag_query(query: Query):
    """
    Perform a RAG query by searching for relevant documents and generating a response
    """
    try:
        # In a real implementation, we would:
        # 1. Generate an embedding for the query
        # 2. Search the vector database for relevant documents
        # 3. Retrieve the context from the search results
        # 4. Generate a response using an LLM with the context

        # For now, we'll simulate the process with placeholder data
        logger.info(f"Processing RAG query: {query.text}")

        # Simulate vector search (in real implementation, we'd vectorize the query first)
        search_results = search_vectors([0.1, 0.2, 0.3, 0.4, 0.5], "physical_ai_docs", limit=3)

        # Build context from search results
        context_texts = [result["payload"]["text"] for result in search_results]
        context = "\n".join(context_texts)

        # Generate response using context and original query
        response_text = f"Based on the Physical AI knowledge base:\n\nQuery: {query.text}\n\nRelevant context: {context}\n\nThis is a simulated RAG response. In a full implementation, an LLM would generate a comprehensive answer using the provided context."

        return {
            "response": response_text,
            "context_used": context_texts,
            "retrieved_documents_count": len(search_results)
        }
    except Exception as e:
        logger.error(f"Error processing RAG query: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error processing query: {str(e)}")

@router.post("/ingest")
async def ingest_documents(request: IngestRequest):
    """
    Ingest documents into the vector database for RAG retrieval
    """
    try:
        logger.info(f"Ingesting {len(request.documents)} documents")

        # Convert documents to the format expected by the ingestion service
        data = [{"text": doc.text, "metadata": doc.metadata} for doc in request.documents]

        result = ingest_data(data)

        return result
    except Exception as e:
        logger.error(f"Error ingesting documents: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error ingesting documents: {str(e)}")

@router.get("/health")
async def rag_health():
    """
    Health check for the RAG service
    """
    try:
        # Try to connect to the vector database
        client = get_qdrant_client()
        # Perform a simple operation to verify connection
        client.get_collections()

        return {"status": "healthy", "service": "RAG"}
    except Exception as e:
        logger.error(f"RAG health check failed: {str(e)}")
        raise HTTPException(status_code=500, detail=f"RAG service unhealthy: {str(e)}")
