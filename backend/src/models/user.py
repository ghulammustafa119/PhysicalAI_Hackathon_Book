from sqlalchemy import Column, Integer, String, DateTime, Boolean
from sqlalchemy.ext.declarative import declarative_base
from datetime import datetime
import enum

Base = declarative_base()

class BackgroundType(enum.Enum):
    """Enum for user background types"""
    SOFTWARE = "software"
    HARDWARE = "hardware"
    RESEARCH = "research"
    EDUCATION = "education"

class User(Base):
    """User model for storing user profile information"""
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    username = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    full_name = Column(String, nullable=True)
    preferred_language = Column(String, default="en", nullable=False)  # Default to English
    software_background = Column(Boolean, default=False)
    hardware_background = Column(Boolean, default=False)
    background_type = Column(String, default=BackgroundType.SOFTWARE.value)  # Store as string
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    is_active = Column(Boolean, default=True)
    is_verified = Column(Boolean, default=False)

    def to_dict(self):
        """Convert user object to dictionary for API responses"""
        return {
            "id": self.id,
            "email": self.email,
            "username": self.username,
            "full_name": self.full_name,
            "preferred_language": self.preferred_language,
            "software_background": self.software_background,
            "hardware_background": self.hardware_background,
            "background_type": self.background_type,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
            "is_active": self.is_active,
            "is_verified": self.is_verified
        }