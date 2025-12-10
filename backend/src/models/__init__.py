"""
Database models for the application
"""

from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy import Column, Integer, String, DateTime, Text
from datetime import datetime


Base = declarative_base()


class BaseModel(Base):
    """
    Base class for all models
    """
    __abstract__ = True

    id = Column(Integer, primary_key=True, index=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class Document(BaseModel):
    """
    Document model for storing document information
    """
    __tablename__ = "documents"

    title = Column(String, index=True)
    content = Column(Text)
    metadata = Column(Text)  # JSON string for document metadata
    embedding_id = Column(String, index=True)  # Reference to Qdrant vector ID
    source_file = Column(String)  # Original file path
    processed_at = Column(DateTime)


# Import all models here to ensure they are registered with SQLAlchemy
__all__ = ["Base", "BaseModel", "Document"]