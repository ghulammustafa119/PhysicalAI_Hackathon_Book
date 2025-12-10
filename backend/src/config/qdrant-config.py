"""
Configuration module for Qdrant vector database
"""

import os
from typing import Optional


class QdrantConfig:
    """Configuration class for Qdrant settings"""

    # Qdrant connection settings
    QDRANT_URL: Optional[str] = os.getenv("QDRANT_URL")
    QDRANT_API_KEY: Optional[str] = os.getenv("QDRANT_API_KEY")
    QDRANT_HOST: str = os.getenv("QDRANT_HOST", "localhost")
    QDRANT_PORT: int = int(os.getenv("QDRANT_PORT", "6333"))

    # Collection settings
    QDRANT_COLLECTION_NAME: str = os.getenv("QDRANT_COLLECTION_NAME", "documents")
    QDRANT_VECTOR_SIZE: int = int(os.getenv("QDRANT_VECTOR_SIZE", "1536"))

    # Connection settings
    QDRANT_TIMEOUT: int = int(os.getenv("QDRANT_TIMEOUT", "10"))

    @classmethod
    def get_connection_params(cls) -> dict:
        """Get connection parameters based on environment"""
        if cls.QDRANT_URL:
            # Remote connection
            params = {
                "url": cls.QDRANT_URL,
                "timeout": cls.QDRANT_TIMEOUT
            }
            if cls.QDRANT_API_KEY:
                params["api_key"] = cls.QDRANT_API_KEY
            return params
        else:
            # Local connection
            return {
                "host": cls.QDRANT_HOST,
                "port": cls.QDRANT_PORT,
                "timeout": cls.QDRANT_TIMEOUT
            }

    @classmethod
    def is_remote(cls) -> bool:
        """Check if using remote Qdrant instance"""
        return cls.QDRANT_URL is not None