from pydantic import BaseModel
from datetime import datetime
from typing import Optional, List
from enum import Enum


class LearningLevel(str, Enum):
    beginner = "beginner"
    intermediate = "intermediate"
    advanced = "advanced"
    expert = "expert"


class LanguageCode(str, Enum):
    en = "en"
    ur = "ur"


class LearningStyle(str, Enum):
    visual = "visual"
    auditory = "auditory"
    reading = "reading"
    kinesthetic = "kinesthetic"


class UserProfileCreate(BaseModel):
    user_id: str
    name: Optional[str] = None
    email: Optional[str] = None


class UserProfileUpdate(BaseModel):
    name: Optional[str] = None
    email: Optional[str] = None


class UserProfileResponse(BaseModel):
    id: int
    user_id: str
    name: Optional[str]
    email: Optional[str]
    created_at: str
    updated_at: str


class UserPreferenceCreate(BaseModel):
    user_id: str
    learning_level: Optional[LearningLevel] = LearningLevel.beginner
    primary_language: Optional[LanguageCode] = LanguageCode.en
    interests: Optional[List[str]] = []
    learning_goals: Optional[List[str]] = []
    education_background: Optional[List[str]] = []
    preferred_learning_style: Optional[List[LearningStyle]] = []
    time_commitment: Optional[int] = 5  # Hours per week (1-20)
    progress_tracking_enabled: Optional[bool] = True
    notification_preferences: Optional[dict] = {}
    accessibility_needs: Optional[str] = None


class UserPreferenceUpdate(BaseModel):
    learning_level: Optional[LearningLevel] = None
    primary_language: Optional[LanguageCode] = None
    interests: Optional[List[str]] = None
    learning_goals: Optional[List[str]] = None
    education_background: Optional[List[str]] = None
    preferred_learning_style: Optional[List[LearningStyle]] = None
    time_commitment: Optional[int] = None  # Hours per week (1-20)
    progress_tracking_enabled: Optional[bool] = None
    notification_preferences: Optional[dict] = None
    accessibility_needs: Optional[str] = None


class UserPreferenceResponse(BaseModel):
    id: int
    user_id: str
    learning_level: LearningLevel
    primary_language: LanguageCode
    interests: List[str]
    learning_goals: List[str]
    education_background: List[str]
    preferred_learning_style: List[LearningStyle]
    time_commitment: int
    progress_tracking_enabled: bool
    notification_preferences: dict
    accessibility_needs: Optional[str]
    created_at: str
    updated_at: str


class UserProgressCreate(BaseModel):
    user_id: str
    completed_chapters: Optional[List[str]] = []
    current_path: Optional[str] = None
    engagement_score: Optional[int] = 0  # 0-100


class UserProgressUpdate(BaseModel):
    completed_chapters: Optional[List[str]] = None
    current_path: Optional[str] = None
    engagement_score: Optional[int] = None


class UserProgressResponse(BaseModel):
    id: int
    user_id: str
    completed_chapters: List[str]
    current_path: Optional[str]
    last_accessed: Optional[str]
    engagement_score: int
    created_at: str
    updated_at: str


class ContentMetadataCreate(BaseModel):
    content_id: str
    title: str
    level: Optional[LearningLevel] = LearningLevel.beginner
    topics: Optional[List[str]] = []
    prerequisites: Optional[List[str]] = []
    language: Optional[LanguageCode] = LanguageCode.en
    learning_styles: Optional[List[LearningStyle]] = []
    estimated_time: Optional[int] = None  # Minutes
    difficulty: Optional[int] = 1  # 1-5 scale
    target_audience: Optional[List[str]] = []


class ContentMetadataUpdate(BaseModel):
    title: Optional[str] = None
    level: Optional[LearningLevel] = None
    topics: Optional[List[str]] = None
    prerequisites: Optional[List[str]] = None
    language: Optional[LanguageCode] = None
    learning_styles: Optional[List[LearningStyle]] = None
    estimated_time: Optional[int] = None  # Minutes
    difficulty: Optional[int] = None  # 1-5 scale
    target_audience: Optional[List[str]] = None


class ContentMetadataResponse(BaseModel):
    id: int
    content_id: str
    title: str
    level: LearningLevel
    topics: List[str]
    prerequisites: List[str]
    language: LanguageCode
    learning_styles: List[LearningStyle]
    estimated_time: Optional[int]
    difficulty: int
    target_audience: List[str]
    created_at: str
    updated_at: str