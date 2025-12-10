from sqlalchemy import create_engine, Column, Integer, String, Text, Boolean, DateTime, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime
import os

# Database configuration
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://user:password@localhost/translation_db")

engine = create_engine(DATABASE_URL)
Base = declarative_base()

class Translation(Base):
    """
    Database model for storing translations
    """
    __tablename__ = "translations"

    id = Column(Integer, primary_key=True, index=True)
    content_id = Column(String, index=True, nullable=False)
    language_code = Column(String, index=True, nullable=False)  # 'en', 'ur'
    original_content = Column(Text, nullable=False)
    translated_content = Column(Text, nullable=True)
    status = Column(String, default="draft")  # 'draft', 'reviewed', 'published'
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    glossary_items = relationship("Glossary", back_populates="translation")

class Glossary(Base):
    """
    Database model for maintaining consistent terminology
    """
    __tablename__ = "glossary"

    id = Column(Integer, primary_key=True, index=True)
    english_term = Column(String, unique=True, nullable=False)
    urdu_translation = Column(String, nullable=False)
    category = Column(String, default="general")  # 'technical', 'general', 'domain_specific'
    approved = Column(Boolean, default=False)
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationship
    translation_id = Column(Integer, ForeignKey("translations.id"))
    translation = relationship("Translation", back_populates="glossary_items")

# Create all tables
def create_tables():
    Base.metadata.create_all(bind=engine)

if __name__ == "__main__":
    create_tables()
    print("Database tables created successfully!")