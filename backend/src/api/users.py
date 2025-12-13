from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime
import enum

from ..models.user import User, BackgroundType
from ..database import get_db
from ..schemas.user import UserCreate, UserUpdate, UserResponse

router = APIRouter(prefix="/users", tags=["users"])

@router.post("/", response_model=UserResponse)
def create_user(user: UserCreate, db: Session = Depends(get_db)):
    """Create a new user profile"""
    # Check if user already exists
    existing_user = db.query(User).filter(
        (User.email == user.email) | (User.username == user.username)
    ).first()

    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User with this email or username already exists"
        )

    # Create new user
    db_user = User(
        email=user.email,
        username=user.username,
        full_name=user.full_name,
        preferred_language=user.preferred_language or "en",
        software_background=user.software_background or False,
        hardware_background=user.hardware_background or False,
        background_type=user.background_type or BackgroundType.SOFTWARE.value
    )

    # For simplicity, we'll hash the password later in a real implementation
    db_user.hashed_password = user.password  # This should be properly hashed in production

    db.add(db_user)
    db.commit()
    db.refresh(db_user)

    return UserResponse(**db_user.to_dict())

@router.get("/{user_id}", response_model=UserResponse)
def get_user(user_id: int, db: Session = Depends(get_db)):
    """Get a specific user by ID"""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    return UserResponse(**user.to_dict())

@router.put("/{user_id}", response_model=UserResponse)
def update_user(user_id: int, user_update: UserUpdate, db: Session = Depends(get_db)):
    """Update user profile information"""
    db_user = db.query(User).filter(User.id == user_id).first()
    if not db_user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    # Update fields if provided
    if user_update.full_name is not None:
        db_user.full_name = user_update.full_name
    if user_update.preferred_language is not None:
        db_user.preferred_language = user_update.preferred_language
    if user_update.software_background is not None:
        db_user.software_background = user_update.software_background
    if user_update.hardware_background is not None:
        db_user.hardware_background = user_update.hardware_background
    if user_update.background_type is not None:
        db_user.background_type = user_update.background_type

    db_user.updated_at = datetime.utcnow()

    db.commit()
    db.refresh(db_user)

    return UserResponse(**db_user.to_dict())

@router.get("/", response_model=List[UserResponse])
def get_users(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """Get a list of users (with pagination)"""
    users = db.query(User).offset(skip).limit(limit).all()
    return [UserResponse(**user.to_dict()) for user in users]

@router.delete("/{user_id}")
def delete_user(user_id: int, db: Session = Depends(get_db)):
    """Delete a user"""
    db_user = db.query(User).filter(User.id == user_id).first()
    if not db_user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    db.delete(db_user)
    db.commit()

    return {"message": "User deleted successfully"}