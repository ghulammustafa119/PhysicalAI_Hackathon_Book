from sqlalchemy import create_engine, Column, Integer, String, Text, Boolean, DateTime, ForeignKey, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime
import os

# Database configuration
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://user:password@localhost/personalization_db")

engine = create_engine(DATABASE_URL)
Base = declarative_base()

class UserProfile(Base):
    """
    Database model for storing user profiles and preferences
    """
    __tablename__ = "user_profiles"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(String, unique=True, index=True, nullable=False)
    name = Column(String, nullable=True)
    email = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    preferences = relationship("UserPreference", back_populates="profile", uselist=False)
    progress = relationship("UserProgress", back_populates="profile", uselist=False)


class UserPreference(Base):
    """
    Database model for storing user preferences
    """
    __tablename__ = "user_preferences"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(String, ForeignKey("user_profiles.user_id"), unique=True, nullable=False)
    learning_level = Column(String, default="beginner")  # beginner, intermediate, advanced, expert
    primary_language = Column(String, default="en")  # en, ur
    interests = Column(JSON, default=list)  # Array of topic interests
    learning_goals = Column(JSON, default=list)  # Array of learning objectives
    education_background = Column(JSON, default=list)  # Array of academic backgrounds
    preferred_learning_style = Column(JSON, default=list)  # visual, auditory, reading, kinesthetic
    time_commitment = Column(Integer, default=5)  # Hours per week (1-20)
    progress_tracking_enabled = Column(Boolean, default=True)
    notification_preferences = Column(JSON, default=dict)
    accessibility_needs = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    profile = relationship("UserProfile", back_populates="preferences")


class UserProgress(Base):
    """
    Database model for tracking user progress
    """
    __tablename__ = "user_progress"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(String, ForeignKey("user_profiles.user_id"), unique=True, nullable=False)
    completed_chapters = Column(JSON, default=list)
    current_path = Column(String, nullable=True)
    last_accessed = Column(DateTime, nullable=True)
    engagement_score = Column(Integer, default=0)  # 0-100
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    profile = relationship("UserProfile", back_populates="progress")


class ContentMetadata(Base):
    """
    Database model for storing content metadata for personalization
    """
    __tablename__ = "content_metadata"

    id = Column(Integer, primary_key=True, index=True)
    content_id = Column(String, unique=True, index=True, nullable=False)
    title = Column(String, nullable=False)
    level = Column(String, default="beginner")  # beginner, intermediate, advanced, expert
    topics = Column(JSON, default=list)  # Array of topics
    prerequisites = Column(JSON, default=list)  # Array of prerequisite content IDs
    language = Column(String, default="en")  # en, ur
    learning_styles = Column(JSON, default=list)  # visual, auditory, reading, kinesthetic
    estimated_time = Column(Integer, nullable=True)  # Minutes
    difficulty = Column(Integer, default=1)  # 1-5 scale
    target_audience = Column(JSON, default=list)  # Array of target audience types
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


# Create all tables
def create_tables():
    Base.metadata.create_all(bind=engine)


if __name__ == "__main__":
    create_tables()
    print("Personalization database tables created successfully!")