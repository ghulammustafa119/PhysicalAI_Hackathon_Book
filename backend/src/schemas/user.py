from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class UserBase(BaseModel):
    email: str
    username: str
    full_name: Optional[str] = None
    preferred_language: Optional[str] = "en"
    software_background: Optional[bool] = False
    hardware_background: Optional[bool] = False
    background_type: Optional[str] = "software"  # software, hardware, research, education

class UserCreate(UserBase):
    password: str

class UserUpdate(BaseModel):
    full_name: Optional[str] = None
    preferred_language: Optional[str] = None
    software_background: Optional[bool] = None
    hardware_background: Optional[bool] = None
    background_type: Optional[str] = None

class UserResponse(UserBase):
    id: int
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    is_active: bool = True
    is_verified: bool = False

    class Config:
        from_attributes = True